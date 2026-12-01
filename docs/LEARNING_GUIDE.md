# TaskFlow AI — Complete Python-to-Production Learning Guide

Welcome! This learning curriculum is written specifically for someone who **already knows Python** and wants to understand **every single layer, file, and technology** inside **TaskFlow AI**—without assuming prior knowledge of Django, Flask, SQL, HTML/CSS/JavaScript, FastAI, Docker, CI/CD, PyInstaller, or Android.

---

## 1. The Big Picture (In Plain Python Terms)

Think of **TaskFlow AI** as **three separate programs** talking to each other over local network ports or SQL:

```text
[ Browser / Android App ]
          |
          |  HTTP requests (HTML forms, JSON fetch calls, Cookies)
          v
  ( Optional Node Gateway in preview: server.ts on :3000 )
          |
          v
+-------------------------------------------------------------+
| 1. MAIN WEB APP: Django + DRF (django_backend/, port 8000)  |
|    - Serves HTML pages (Login, Tasks, Kanban, Analytics)    |
|    - Serves JSON REST APIs (/api/tasks/, /api/analytics/)   |
|    - Enforces user accounts, permissions & CSRF security    |
+-------------------+-----------------------------------------+
                    |                         |
        SQL queries |                         | HTTP POST JSON (3s timeout)
                    v                         v
+-------------------------------+   +-----------------------------------+
| 2. DATABASE (PostgreSQL/SQLite)|  | 3. ML MICROSERVICE (flask_ml_service/|
|    - Stores Users, Categories,|   |    port 5001)                     |
|      Tasks, Prediction Logs   |   |    - Loads ml/models/priority_model.pkl
+-------------------------------+   |    - Runs FastAI AWD_LSTM inference |
                                    |    - Returns LOW / MEDIUM / HIGH  |
                                    +-----------------------------------+
```

Why isn't everything just one giant Python script?
1. **Persistence (`PostgreSQL` / `SQLite`):** Python variables disappear when a script exits. A relational database saves users and tasks permanently on disk and lets you filter/count them quickly.
2. **Web Framework (`Django` + `Django REST Framework`):** Instead of parsing raw HTTP text with Python's `socket` module, Django handles URLs, user logins, password hashing, HTML templates, database models, and security automatically.
3. **Microservice Separation (`Flask` + `FastAI/PyTorch`):** PyTorch neural networks use ~200–600 MB of RAM. Putting the ML model inside a single **Flask** service lets you run multiple lightweight **Django** workers without duplicating the ML model in every worker—and if the ML service ever restarts or times out, Django stays online.

---

## 2. Study Curriculum (Read in Order)

| Chapter | Topic | What You Will Learn |
| :--- | :--- | :--- |
| **[Chapter 1](learn/01_WEB_FUNDAMENTALS_AND_DJANGO.md)** | **Web & Django Core** | HTTP (`GET`/`POST`/`PATCH`), `.venv`, `.env`, Django settings, URLs, Auth, Forms, Views, WSGI/Gunicorn |
| **[Chapter 2](learn/02_DATABASE_SQL_AND_DJANGO_ORM.md)** | **Databases, SQL & ORM** | Relational tables, Primary/Foreign Keys, Indexes, `models.py`, Migrations, SQL vs ORM aggregations |
| **[Chapter 3](learn/03_DRF_APIS_AND_FRONTEND.md)** | **APIs & Frontend UI** | Django Templates, HTML5, CSS3, Bootstrap 5, JavaScript for Python devs, Drag-and-Drop Kanban, DRF ViewSets |
| **[Chapter 4](learn/04_FLASK_AND_FASTAI_ML.md)** | **Flask & FastAI ML** | Flask vs Django, Blueprints, `AWD_LSTM` text classification, `fit_one_cycle`, `ml_client.py` resilient HTTP |
| **[Chapter 5](learn/05_TESTING_LINTING_DOCKER_AND_CICD.md)** | **QA, DevOps & Releases** | Pytest, Ruff, Docker & Compose, Git Flow, GitHub Actions CI/CD, PyInstaller `.exe`/`.app`, Android `.apk`, `server.ts` |

---

## 3. Complete Repository Map (Every Directory Explained)

| Path | Role in the Project |
| :--- | :--- |
| `django_backend/` | Main Django web application (`manage.py`, `config/`, `accounts/`, `tasks/`, `templates/`, `static/`, `Dockerfile`) |
| `flask_ml_service/` | Standalone Flask ML REST API (`app.py`, `routes/predict.py`, `services/classifier.py`, `Dockerfile`) |
| `ml/` | Synthetic dataset generator (`dataset/build_dataset.py`), FastAI trainer (`train.py`), evaluator (`evaluate.py`), saved model (`models/`) |
| `tests/` | Automated Pytest suite covering auth, tasks CRUD, Kanban API, Flask ML, analytics, E2E, and packaging |
| `release_packaging/` | Cross-platform standalone launcher (`desktop_launcher.py`), PyInstaller spec (`taskflow.spec`), 32-bit lite deps |
| `mobile_android/` | Native Kotlin Android WebView project (`MainActivity.kt`, Gradle configs) that builds universal `.apk` files |
| `.github/workflows/` | GitHub Actions automation: `ci.yml` (test+lint+Docker), `cd.yml` (SSH deploy), `release.yml` (all-OS builds) |
| `server.ts` | Lightweight Node.js HTTP proxy on port `3000` used by AI Studio preview to boot Flask + Django together |
| `docker-compose.yml` | Runs `db` (PostgreSQL), `ml-service` (Flask), and `web` (Django) together in isolated containers |
| `pyproject.toml` | Configuration for **Ruff** (linter/formatter) and **Pytest** |
| `requirements.txt` | Pinned Python dependencies for local development |
| `.env.example` / `.env` | Environment variable template vs your private local secrets (`.env` is ignored by Git!) |
| `docs/` | Engineering specs (`SRS.md`, `ARCHITECTURE.md`, `DATABASE_DESIGN.md`, etc.) + this `learn/` curriculum |

---

## 4. Safe Hands-On Commands to Explore Locally

Run these inside `/app/applet` using the existing `.venv` (nothing here pushes to Git or modifies production data):

```bash
# 1. Check code style with Ruff
.venv/bin/ruff check .

# 2. Run the entire 21-test suite using SQLite
DB_ENGINE=sqlite .venv/bin/pytest -v

# 3. Inspect Django ORM interactively inside a shell (Ctrl+D to exit)
DB_ENGINE=sqlite .venv/bin/python django_backend/manage.py shell

# 4. Run the standalone cross-platform launcher self-check
.venv/bin/python release_packaging/desktop_launcher.py --check --no-browser
```

> **Note:** Check the existing architecture docs anytime alongside these guides: [`ARCHITECTURE.md`](ARCHITECTURE.md), [`DATABASE_DESIGN.md`](DATABASE_DESIGN.md), [`API_SPECIFICATION.md`](API_SPECIFICATION.md), and [`SQL_QUERIES.md`](SQL_QUERIES.md).
