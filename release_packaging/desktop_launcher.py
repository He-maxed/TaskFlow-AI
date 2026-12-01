"""Cross-platform standalone launcher for TaskFlow AI (Windows, macOS, Linux)."""

from __future__ import annotations

import argparse
import logging
import os
import platform
import secrets
import signal
import sys
import threading
import webbrowser
from pathlib import Path

from werkzeug.serving import make_server

logger = logging.getLogger("taskflow.launcher")


def get_bundle_root() -> Path:
    """Return the root directory containing django_backend, flask_ml_service, and ml."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def get_user_data_dir() -> Path:
    """Return an OS-appropriate writable directory for persistent SQLite data and secrets."""
    override = os.getenv("TASKFLOW_DATA_DIR")
    if override:
        data_dir = Path(override)
    elif sys.platform == "win32":
        base = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        data_dir = base / "TaskFlowAI"
    elif sys.platform == "darwin":
        data_dir = Path.home() / "Library" / "Application Support" / "TaskFlowAI"
    else:
        base = Path(os.getenv("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        data_dir = base / "taskflow-ai"

    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def ensure_secret_key(data_dir: Path) -> str:
    """Return DJANGO_SECRET_KEY from env or generate and persist one locally."""
    existing = os.getenv("DJANGO_SECRET_KEY", "").strip()
    if existing and existing != "change-me-to-a-long-random-secret-key":
        return existing

    key_file = data_dir / ".secret_key"
    if key_file.exists():
        stored = key_file.read_text(encoding="utf-8").strip()
        if stored:
            return stored

    generated = secrets.token_urlsafe(50)
    key_file.write_text(generated, encoding="utf-8")
    try:
        os.chmod(key_file, 0o600)
    except OSError:
        pass
    return generated


def configure_runtime_environment(bundle_root: Path, data_dir: Path, flask_port: int) -> None:
    """Configure environment variables and sys.path before importing Django or Flask."""
    django_dir = bundle_root / "django_backend"
    for entry in (str(bundle_root), str(django_dir)):
        if entry not in sys.path:
            sys.path.insert(0, entry)

    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
    os.environ.setdefault("DB_ENGINE", "sqlite")
    os.environ.setdefault("SQLITE_PATH", str(data_dir / "taskflow.sqlite3"))
    os.environ["DJANGO_SECRET_KEY"] = ensure_secret_key(data_dir)
    os.environ.setdefault("DJANGO_DEBUG", "False")
    os.environ.setdefault("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

    static_root = django_dir / "staticfiles"
    if static_root.exists():
        os.environ.setdefault("TASKFLOW_STATIC_ROOT", str(static_root))

    model_path = bundle_root / "ml" / "models" / "priority_model.pkl"
    os.environ.setdefault("ML_MODEL_PATH", str(model_path))
    os.environ.setdefault("ML_SERVICE_URL", f"http://127.0.0.1:{flask_port}")


def has_fastai_runtime() -> bool:
    """Return True if FastAI and PyTorch are available in the current Python runtime."""
    try:
        import fastai.learner  # noqa: F401
        import torch  # noqa: F401

        return True
    except ImportError:
        return False


def run_django_migrations() -> None:
    """Apply database migrations in-process so frozen binaries need no subprocess Python."""
    from django.core.management import execute_from_command_line

    execute_from_command_line(["manage.py", "migrate", "--noinput"])


def start_flask_server(host: str, port: int):
    """Create and start the Flask ML microservice in a daemon thread."""
    from flask_ml_service.app import create_app

    flask_app = create_app()
    server = make_server(host, port, flask_app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, name="flask-ml-server", daemon=True)
    thread.start()
    return server


def main(argv: list[str] | None = None) -> int:
    """Entry point for TaskFlow AI standalone desktop runtime."""
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(levelname)s %(name)s: %(message)s",
    )

    parser = argparse.ArgumentParser(description="TaskFlow AI Standalone Launcher")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Web UI port (default: 8000)")
    parser.add_argument("--ml-port", type=int, default=5001, help="Flask ML port (default: 5001)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate environment, run migrations, and exit cleanly without starting HTTP servers",
    )
    args = parser.parse_args(argv)

    bundle_root = get_bundle_root()
    data_dir = get_user_data_dir()
    configure_runtime_environment(bundle_root, data_dir, args.ml_port)

    ml_available = has_fastai_runtime() and Path(os.environ["ML_MODEL_PATH"]).exists()
    logger.info(
        "TaskFlow AI starting on %s (%s), data_dir=%s, local_ml=%s",
        platform.system(),
        platform.machine(),
        data_dir,
        ml_available,
    )

    run_django_migrations()

    if args.check:
        logger.info("Self-check passed cleanly.")
        return 0

    flask_server = None
    if ml_available:
        flask_server = start_flask_server(args.host, args.ml_port)
        logger.info("Flask ML microservice listening on http://%s:%s", args.host, args.ml_port)
    else:
        os.environ["FLASK_SKIP_MODEL_LOAD"] = "1"
        logger.info(
            "Local FastAI ML runtime not bundled; priority predictions require remote "
            "ML_SERVICE_URL or manual priority selection."
        )

    from django.core.wsgi import get_wsgi_application
    from whitenoise import WhiteNoise

    wsgi_app = get_wsgi_application()
    static_root = Path(os.environ.get("TASKFLOW_STATIC_ROOT", ""))
    if static_root.exists():
        wsgi_app = WhiteNoise(wsgi_app, root=str(static_root), prefix="static/")

    web_server = make_server(args.host, args.port, wsgi_app, threaded=True)
    app_url = f"http://{args.host}:{args.port}/"
    logger.info("TaskFlow AI Web UI listening at %s", app_url)

    if not args.no_browser and os.getenv("TASKFLOW_NO_BROWSER", "0") != "1":
        threading.Timer(0.8, lambda: webbrowser.open(app_url)).start()

    def _shutdown(_signum=None, _frame=None):
        logger.info("Shutting down TaskFlow AI...")
        threading.Thread(target=web_server.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, _shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _shutdown)

    try:
        web_server.serve_forever()
    finally:
        if flask_server is not None:
            flask_server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
