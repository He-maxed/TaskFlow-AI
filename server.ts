import "dotenv/config";
import http from "node:http";
import net from "node:net";
import path from "node:path";
import { spawn, spawnSync, type ChildProcess } from "node:child_process";

const PORT = Number(process.env.PORT || 3000);
const DJANGO_PORT = Number(process.env.DJANGO_PORT || 8001);
const FLASK_PORT = Number(process.env.FLASK_PORT || 5001);
const ROOT_DIR = process.cwd();
const VENV_BIN = path.join(ROOT_DIR, ".venv", "bin");
const PYTHON_BIN = path.join(VENV_BIN, "python");
const GUNICORN_BIN = path.join(VENV_BIN, "gunicorn");
const DJANGO_DIR = path.join(ROOT_DIR, "django_backend");

function isPortOpen(host: string, port: number, timeoutMs = 400): Promise<boolean> {
  return new Promise((resolve) => {
    const socket = new net.Socket();
    let settled = false;
    const done = (result: boolean) => {
      if (!settled) {
        settled = true;
        socket.destroy();
        resolve(result);
      }
    };
    socket.setTimeout(timeoutMs);
    socket.once("connect", () => done(true));
    socket.once("timeout", () => done(false));
    socket.once("error", () => done(false));
    socket.connect(port, host);
  });
}

const children: ChildProcess[] = [];

function shutdownChildren() {
  for (const child of children) {
    if (!child.killed) {
      child.kill("SIGTERM");
    }
  }
}

process.on("SIGINT", () => {
  shutdownChildren();
  process.exit(0);
});
process.on("SIGTERM", () => {
  shutdownChildren();
  process.exit(0);
});
process.on("exit", shutdownChildren);

let djangoReady = false;
let startupError: string | null = null;

async function startPythonStack() {
  try {
    const pgHost = process.env.POSTGRES_HOST || "localhost";
    const pgPort = Number(process.env.POSTGRES_PORT || 5432);
    const pgUp = await isPortOpen(pgHost, pgPort, 400);

    const appUrl = process.env.APP_URL || "";
    const iframeHttps = appUrl.startsWith("https://") ? "1" : "0";

    const sharedEnv: NodeJS.ProcessEnv = {
      ...process.env,
      DB_ENGINE: pgUp ? process.env.DB_ENGINE || "postgresql" : "sqlite",
      ALLOW_IFRAME: "1",
      DJANGO_IFRAME_HTTPS: iframeHttps,
      ML_SERVICE_URL: `http://127.0.0.1:${FLASK_PORT}`,
      ML_MODEL_PATH: process.env.ML_MODEL_PATH || "ml/models/priority_model.pkl",
      PYTHONUNBUFFERED: "1",
    };

    const flaskUp = await isPortOpen("127.0.0.1", FLASK_PORT, 300);
    if (!flaskUp) {
      const flaskProc = spawn(
        GUNICORN_BIN,
        [
          "--bind",
          `127.0.0.1:${FLASK_PORT}`,
          "--workers",
          "1",
          "--timeout",
          "60",
          "flask_ml_service.app:app",
        ],
        { cwd: ROOT_DIR, env: sharedEnv, stdio: "inherit" }
      );
      children.push(flaskProc);
    }

    const migrateRes = spawnSync(
      PYTHON_BIN,
      [path.join(DJANGO_DIR, "manage.py"), "migrate", "--noinput"],
      { cwd: ROOT_DIR, env: sharedEnv, stdio: "inherit" }
    );
    if (migrateRes.status !== 0) {
      throw new Error(`Django migrate exited with status ${migrateRes.status}`);
    }

    const staticRes = spawnSync(
      PYTHON_BIN,
      [path.join(DJANGO_DIR, "manage.py"), "collectstatic", "--noinput"],
      { cwd: ROOT_DIR, env: sharedEnv, stdio: "inherit" }
    );
    if (staticRes.status !== 0) {
      throw new Error(`Django collectstatic exited with status ${staticRes.status}`);
    }

    const djangoUp = await isPortOpen("127.0.0.1", DJANGO_PORT, 300);
    if (!djangoUp) {
      const djangoProc = spawn(
        GUNICORN_BIN,
        [
          "--chdir",
          DJANGO_DIR,
          "--bind",
          `127.0.0.1:${DJANGO_PORT}`,
          "--workers",
          "1",
          "--threads",
          "4",
          "--timeout",
          "60",
          "config.wsgi:application",
        ],
        { cwd: ROOT_DIR, env: sharedEnv, stdio: "inherit" }
      );
      children.push(djangoProc);
    }

    for (let i = 0; i < 40; i++) {
      if (await isPortOpen("127.0.0.1", DJANGO_PORT, 300)) {
        djangoReady = true;
        return;
      }
      await new Promise((r) => setTimeout(r, 250));
    }
    throw new Error("Timed out waiting for Django Gunicorn to accept connections");
  } catch (err) {
    startupError = err instanceof Error ? err.message : String(err);
    console.error("Failed to start TaskFlow AI Python services:", startupError);
  }
}

const server = http.createServer((req, res) => {
  if (!djangoReady) {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    if (startupError) {
      res.end(
        `<!doctype html><html><body style="font-family:system-ui;padding:2rem"><h2>TaskFlow AI Startup Error</h2><pre>${startupError}</pre></body></html>`
      );
    } else {
      res.end(
        '<!doctype html><html><head><meta http-equiv="refresh" content="2"><title>TaskFlow AI</title></head><body style="font-family:system-ui;display:grid;place-items:center;min-height:100vh;margin:0;background:#f8f9fa"><div style="text-align:center"><h3>Starting TaskFlow AI...</h3><p style="color:#6c757d">Booting Django &amp; FastAI ML services.</p></div></body></html>'
      );
    }
    return;
  }

  const headers: http.OutgoingHttpHeaders = { ...req.headers };
  if (!headers["x-forwarded-proto"] && process.env.APP_URL?.startsWith("https://")) {
    headers["x-forwarded-proto"] = "https";
  }

  const proxyReq = http.request(
    {
      hostname: "127.0.0.1",
      port: DJANGO_PORT,
      path: req.url || "/",
      method: req.method,
      headers,
    },
    (proxyRes) => {
      res.writeHead(proxyRes.statusCode || 502, proxyRes.headers);
      proxyRes.pipe(res, { end: true });
    }
  );

  proxyReq.on("error", (err) => {
    if (!res.headersSent) {
      res.writeHead(502, { "Content-Type": "text/plain; charset=utf-8" });
    }
    res.end(`Upstream Django error: ${err.message}`);
  });

  req.pipe(proxyReq, { end: true });
});

server.listen(PORT, "0.0.0.0", () => {
  console.log(`TaskFlow AI preview gateway listening on http://0.0.0.0:${PORT}`);
  void startPythonStack();
});
