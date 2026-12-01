# Chapter 5: Testing, Linting, Docker, CI/CD & Multi-Platform Releases

Professional engineering isn't finished when code "works on my machine." This chapter explains how TaskFlow AI is tested, linted, containerized, automated, previewed, and packaged for Windows, macOS, Linux, and Android.

---

## 1. Code Quality & Automated Testing (`Ruff` + `Pytest`)

### Static Linting with Ruff (`pyproject.toml`)
**Ruff** checks Python code *without running it*, catching bugs and style inconsistencies in milliseconds:
- Rules enabled in `pyproject.toml`:
  - `E` / `W` (PEP 8 spacing, max line length 100)
  - `F` (Pyflakes: unused imports, undefined variables)
  - `I` (`isort`: consistent alphabetical import grouping)
  - `B` (`flake8-bugbear`: common Python footguns)
- Run anytime: `.venv/bin/ruff check .`

### Automated Testing with Pytest (`tests/`)
Instead of manually clicking through forms after every edit, **Pytest** verifies everything automatically (`21 passed`):
- **`tests/conftest.py`:** Shared setup (`pytest_configure()` defaults to SQLite) and reusable **fixtures** (`user_a`, `user_b`, `auth_client`, `sample_category`).
- **`tests/test_auth.py`:** Tests registration, weak password rejection, duplicate email rejection, unauthenticated redirects, and cross-user task isolation (`user_b` gets `404` on `user_a`'s task).
- **`tests/test_tasks.py`:** Tests task CRUD, search/filtering, and Kanban `PATCH /api/tasks/{id}/`.
- **`tests/test_ml_and_flask.py`:** Uses `monkeypatch` to replace `requests.post` and test ML timeouts/successes fast without starting live servers, plus Flask's `app.test_client()` for `/health`, `/model-info`, `/predict-priority`.
- **`tests/test_analytics_and_e2e.py`:** Verifies analytics counts and an end-to-end user journey.
- **`tests/test_packaging.py`:** Runs `release_packaging/desktop_launcher.py --check` in an isolated subprocess to verify standalone DB creation and migrations.

---

## 2. Docker & Docker Compose (`Dockerfile` + `docker-compose.yml`)

A **Docker Image** packages Linux + Python 3.11 + system libraries + pip dependencies + your code into a single reproducible snapshot built from a `Dockerfile`. A **Container** is a running instance of that image.

### Our Two Custom Images
1. **`django_backend/Dockerfile`:**
   - Starts from `python:3.11-slim`, installs `libpq5` (needed by PostgreSQL) and `curl`.
   - Installs Django, DRF, `psycopg[binary]`, Gunicorn, WhiteNoise.
   - Runs `collectstatic --noinput` at build time, then on startup runs migrations and Gunicorn on port `8000`.
2. **`flask_ml_service/Dockerfile`:**
   - Installs CPU-only PyTorch (`--index-url https://download.pytorch.org/whl/cpu`—much smaller than CUDA GPU builds!) + FastAI + Flask.
   - Copies `ml/` and `flask_ml_service/`, runs `python -m ml.train --epochs 12` during image build so `priority_model.pkl` is baked into the image, and starts Gunicorn on port `5001`.

### Orchestrating Services (`docker-compose.yml`)
Docker Compose boots 3 containers on an isolated virtual network:
- **`db` (`postgres:16-alpine`):** Persistent data stored in a Docker named volume (`postgres_data:/var/lib/postgresql/data`) so stopping containers never deletes tasks.
- **`ml-service`:** Waits until `/health` returns `200`.
- **`web`:** Uses `depends_on: condition: service_healthy` so Django doesn't start until PostgreSQL and Flask ML are actually ready! Notice inside Docker networking, Django connects to `POSTGRES_HOST=db` and `ML_SERVICE_URL=http://ml-service:5001` using Docker's built-in service DNS names.

---

## 3. Git Workflow & CI/CD (`.github/workflows/`)

- **Branches:** Features are built on `feature/*` branches, merged into `develop`, and released to `main` with semantic tags (`v1.0.0`).
- **`.github/workflows/ci.yml`:** Runs automatically on every push/PR: installs dependencies, runs `ruff check .`, runs `pytest -v`, and verifies both Dockerfiles build cleanly.
- **`.github/workflows/cd.yml`:** On pushes to `main` or `v*` tags, builds images and optionally deploys over SSH (`appleboy/ssh-action`) and verifies `/health/`.

---

## 4. Runtime Preview Gateway (`server.ts` + `package.json`)

Why is there a small `server.ts` TypeScript file in a Python repository?
Because the AI Studio cloud preview environment expects `npm run dev` on port **`3000`**.
`server.ts` is simply a **reverse proxy & process supervisor** (not a React frontend!):
1. Checks whether PostgreSQL is listening; falls back to `DB_ENGINE=sqlite` if absent.
2. Starts Flask ML (`gunicorn` on `127.0.0.1:5001`).
3. Runs Django `migrate` + `collectstatic` and starts Django (`gunicorn` on `127.0.0.1:8001` with `ALLOW_IFRAME=1` & `SameSite=None; Secure` cookies so login/CSRF work inside HTTPS `<iframe>` previews).
4. Forwards all port `3000` HTTP traffic straight to Django!

---

## 5. Multi-Platform Desktop & Mobile Releases (`release_packaging/` & `mobile_android/`)

Defined in `.github/workflows/release.yml` (runs on GitHub's native Linux, macOS, and Windows runners when tagged `v*`):

1. **Cross-Platform Desktop Launcher (`release_packaging/desktop_launcher.py`):**
   - Uses `werkzeug.serving.make_server(..., threaded=True)` instead of `gunicorn` (because Gunicorn uses Unix `fcntl` and does not run on Windows).
   - Stores user data & `.secret_key` safely in the OS user data folder (`%LOCALAPPDATA%\TaskFlowAI` on Windows, `~/Library/Application Support/TaskFlowAI` on macOS, `~/.local/share/taskflow-ai` on Linux).
   - **PyInstaller (`release_packaging/taskflow.spec`):** Freezes Python + Django + Flask + static assets into native executables for **Linux (`x86_64`, `arm64`)**, **macOS (`arm64` Apple Silicon, `x86_64` Intel `.app.zip`)**, and **Windows 64-bit (`TaskFlowAI-win64.exe`)**.
   - **Windows 32-bit (`TaskFlowAI-win32-lite.exe`):** PyTorch/FastAI stopped publishing 32-bit Windows wheels (`win32`), so `TASKFLOW_BUILD_LITE=1` + `requirements-lite.txt` compiles a lightweight 32-bit `.exe` without PyTorch (users select priority manually or point `ML_SERVICE_URL` to a remote ML server).
2. **Android APK (`mobile_android/`):**
   - A Kotlin `AppCompatActivity` (`MainActivity.kt`) using Android `WebView` + `CookieManager` + a configurable **Server URL** dialog (`SharedPreferences`).
   - `app/build.gradle.kts` enables all Android ABIs (`armeabi-v7a`, `arm64-v8a`, `x86`, `x86_64`) and compiles `TaskFlowAI-android-universal.apk` via Gradle on GitHub Actions.

---

**Return to Hub:** [Master Learning Guide ->](../LEARNING_GUIDE.md)
