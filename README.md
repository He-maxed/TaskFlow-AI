# TaskFlow AI

**Full-Stack Intelligent Task Management Platform** (`v1.0.0`)

TaskFlow AI helps individuals manage tasks, track productivity, organize workflows on a 3-column Kanban board, and receive FastAI-powered task priority recommendations (`LOW`, `MEDIUM`, `HIGH`) served through a Flask microservice alongside a Django + PostgreSQL backend.

---

## Key Features

- **Authentication & Isolation (`accounts/`):** Registration with password/email validation, login/logout, session security, and strict per-user data isolation.
- **Task & Category Management (`tasks/`):** Full CRUD, deadlines with overdue indicators, custom colored categories, keyword search, and multi-criteria filtering.
- **Kanban Board (`/kanban/`):** Drag-and-drop and dropdown status transitions across `Pending`, `In Progress`, and `Completed` persisted via DRF `PATCH /api/tasks/{id}/`.
- **AI Priority Prediction (`ml/` + `flask_ml_service/`):** FastAI `AWD_LSTM` text classifier exposed via Flask (`/predict-priority`, `/health`, `/model-info`), integrated into Django with a 3s timeout, graceful non-blocking fallback, manual override support, and `PriorityPredictionLog` audit trail.
- **Productivity Analytics (`/analytics/`):** Real-time ORM aggregations for total, completed, pending, in-progress, overdue, priority breakdown, completion rate, and AI acceptance/override rates.

---

## Quick Start (Docker Compose)

```bash
cp .env.example .env
docker compose up -d --build
```
- Django Web App: `http://localhost:8000` (health: `/health/`)
- Flask ML Service: `http://localhost:5001` (health: `/health`)

See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) for local virtual environment setup and CI/CD secret configuration.

---

## Documentation Index

- **[`docs/LEARNING_GUIDE.md`](docs/LEARNING_GUIDE.md) — Complete Python-to-Production Learning Curriculum** (Django, SQL/ORM, HTML/CSS/Bootstrap/JS, DRF, Flask, FastAI ML, Docker, Pytest, CI/CD, Desktop & Android packaging)
- [`docs/SRS.md`](docs/SRS.md) — Software Requirements Specification
- [`docs/PROJECT_PLAN.md`](docs/PROJECT_PLAN.md) — WBS, milestones, estimates, risk register, DoD
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — Architecture, UML, and sequence diagrams
- [`docs/DATABASE_DESIGN.md`](docs/DATABASE_DESIGN.md) — ER diagram, schema, constraints, indexes
- [`docs/API_SPECIFICATION.md`](docs/API_SPECIFICATION.md) — Flask & DRF API contracts
- [`docs/SQL_QUERIES.md`](docs/SQL_QUERIES.md) — SQL & Django ORM query catalog
- [`docs/TESTING.md`](docs/TESTING.md) — QA results, live ML check, and bug register
- [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) — Local, Docker Compose, CI/CD, and multi-platform release guide
- [`CHANGELOG.md`](CHANGELOG.md) — Release history (`v1.0.0`)
- Continuity System: [`PROJECT_STATE.md`](PROJECT_STATE.md), [`PROJECT_HANDOVER.md`](PROJECT_HANDOVER.md), [`TASK_TRACKER.md`](TASK_TRACKER.md), [`DECISIONS.md`](DECISIONS.md), [`docs/SESSION_LOG.md`](docs/SESSION_LOG.md), [`docs/RESUME_PROMPT.md`](docs/RESUME_PROMPT.md)
