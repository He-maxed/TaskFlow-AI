# Changelog

All notable changes to **TaskFlow AI** are documented in this file following [Semantic Versioning](https://semver.org/).

---

## [1.0.0] - 2026-12-01

### Added
- **Authentication (`accounts`):** Registration with unique email and Django password validation, Bootstrap 5 login/logout views, and per-user data isolation.
- **Task Management (`tasks`):** Models (`Category`, `Task`, `PriorityPredictionLog`), migrations (`0001_initial.py`), CRUD views, keyword search, multi-filter support, overdue detection, and DRF `TaskViewSet`.
- **Kanban Board:** Three-column board (`Pending`, `In Progress`, `Completed`) with drag-and-drop and dropdown transitions (`static/js/kanban.js`).
- **FastAI Priority Model (`ml`):** Synthetic demonstration dataset generator (`build_dataset.py`), compact `AWD_LSTM` training (`train.py`), and evaluation report (`evaluate.py`).
- **Flask ML Microservice (`flask_ml_service`):** REST endpoints `POST /predict-priority`, `GET /health`, and `GET /model-info`.
- **Django-Flask Integration:** `ml_client.py` with 3s timeout, non-blocking fallback, UI prediction helper (`priority_predict.js`), manual override persistence, and `PriorityPredictionLog` audit history.
- **Productivity Analytics:** `analytics.py` ORM aggregations and dashboard template (`total`, `completed`, `pending`, `overdue`, priority distribution, completion rate, AI acceptance rate).
- **QA, CI/CD & Docker:** 16 Pytest unit/integration/E2E tests, Ruff configuration (`pyproject.toml`), `.github/workflows/ci.yml` & `cd.yml`, `Dockerfile`s, `docker-compose.yml`, and full SDLC documentation (`docs/`).

### Configuration
- Added `whitenoise` for production static asset serving in Docker.
- Updated `metadata.json` and `index.html` with `TaskFlow AI` identity.
