# Deployment Guide (`docs/DEPLOYMENT.md`)

| Field | Value |
| :--- | :--- |
| **Document ID** | DEP-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 13 — Containerization & Deployment |

---

## 1. Local Development Setup (Without Docker)

1. Create and activate a Python 3.11+ virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --index-url https://download.pytorch.org/whl/cpu torch
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and configure `DJANGO_SECRET_KEY` and PostgreSQL credentials.
3. Train and evaluate the FastAI demonstration model:
   ```bash
   python -m ml.dataset.build_dataset
   python -m ml.train --epochs 12
   python -m ml.evaluate
   ```
4. Apply Django migrations and start services:
   ```bash
   python django_backend/manage.py migrate
   python -m flask_ml_service.app
   python django_backend/manage.py runserver 0.0.0.0:8000
   ```

---

## 2. Containerized Local & Production Deployment (Docker Compose)

1. Copy `.env.example` to `.env` and set strong production secrets (`DJANGO_SECRET_KEY`, `POSTGRES_PASSWORD`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_DEBUG=False`).
2. Build and launch all services (`db`, `ml-service`, `web`):
   ```bash
   docker compose up -d --build
   ```
3. Verify container health checks:
   ```bash
   docker compose ps
   curl -fsS http://localhost:5001/health
   curl -fsS http://localhost:8000/health/
   ```

---

## 3. CI/CD Deployment Secrets (GitHub Actions)

Configure in GitHub Settings -> Secrets and variables -> Actions:
- `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_SSH_KEY`, `DEPLOY_PATH`, `PUBLIC_APP_URL`

---

## 4. Multi-Platform & Multi-Architecture Releases

`.github/workflows/release.yml` builds native release artifacts automatically on pushes to `main`, `v*` tags, and manual `workflow_dispatch`:

| Target Platform | Architectures | Output Artifact | Notes |
| :--- | :--- | :--- | :--- |
| **Linux** | `x86_64`, `arm64` | `TaskFlowAI-linux-<arch>.tar.gz` | Full Django + Flask + FastAI bundle |
| **macOS** | `arm64` (Apple Silicon), `x86_64` (Intel) | `TaskFlowAI-macos-<arch>.app.zip` | Native `.app` bundle via PyInstaller |
| **Windows 64-bit** | `x64` (`amd64`) | `TaskFlowAI-windows-x64.zip` (`TaskFlowAI-win64.exe`) | Full Django + Flask + FastAI bundle |
| **Windows 32-bit** | `x86` (`win32`) | `TaskFlowAI-windows-x86-32bit-lite.zip` (`TaskFlowAI-win32-lite.exe`) | Lite Django + SQLite client (PyTorch drops win32 wheels; supports remote `ML_SERVICE_URL`) |
| **Android** | `armeabi-v7a`, `arm64-v8a`, `x86`, `x86_64` | `TaskFlowAI-android-universal.apk` | Kotlin WebView client in `mobile_android/` with configurable Server URL |
| **Docker** | `linux/amd64`, `linux/arm64` | Multi-arch OCI images (`web`, `ml`) | Built via `docker buildx` |

You can also run the cross-platform launcher directly from Python on Windows, macOS, or Linux:

```bash
python release_packaging/desktop_launcher.py --port 8000 --ml-port 5001
```

