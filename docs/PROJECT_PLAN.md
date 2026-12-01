# Project Plan (`docs/PROJECT_PLAN.md`)

| Field | Value |
| :--- | :--- |
| **Document ID** | PLAN-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 2 — Project Planning |

---

## 1. Work Breakdown Structure (WBS)

- **1.0 Initiation & Requirements:** Repo setup, continuity files, `docs/SRS.md`
- **2.0 Planning & System Design:** `PROJECT_PLAN.md`, `ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `API_SPECIFICATION.md`
- **3.0 Development Environment:** Python `.venv`, `requirements.txt`, `.env.example`, `pyproject.toml`
- **4.0 Core Implementation (`feature/*` branches):**
  - `feature/django-auth` (Auth & user isolation)
  - `feature/task-management` (CRUD, categories, search/filter)
  - `feature/kanban-ui` (3-column Kanban board + JS transitions)
  - `feature/fastai-model` (Synthetic dataset, FastAI text classifier, evaluation)
  - `feature/flask-api` (`/predict-priority`, `/health`, `/model-info`)
  - `feature/ml-integration` (Django-Flask HTTP client, fallback, prediction log)
  - `feature/analytics` (Productivity stats & AI override insights)
- **5.0 Database Engineering & QA:** `docs/SQL_QUERIES.md`, `tests/`, `docs/TESTING.md`
- **6.0 DevOps, Containerization & Release:** `.github/workflows/`, Dockerfiles, `docker-compose.yml`, `docs/DEPLOYMENT.md`, `v1.0.0`

---

## 2. Milestones & Time Estimates (8.0h Core Scope)

| Milestone | Scope | Est. | Output |
| :--- | :--- | :--- | :--- |
| **M1** | Requirements & Continuity Baseline | 0.5h | `docs/SRS.md`, continuity files |
| **M2** | Planning & System Design | 0.75h | `PROJECT_PLAN.md`, `ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `API_SPECIFICATION.md` |
| **M3** | Environment & Dependencies | 0.5h | `.venv`, `requirements.txt`, `.env.example` |
| **M4** | Django Auth, Tasks CRUD & Kanban UI | 2.25h | `accounts/`, `tasks/`, Bootstrap 5 templates |
| **M5** | FastAI Model & Flask ML Microservice | 1.5h | `ml/`, `flask_ml_service/` |
| **M6** | Integration, Analytics & SQL Catalog | 1.0h | `ml_client.py`, `analytics.py`, `SQL_QUERIES.md` |
| **M7** | QA, Ruff, CI/CD, Docker & Release | 1.5h | `tests/`, `TESTING.md`, `.github/workflows/`, Docker, `v1.0.0` |

---

## 3. Task Backlog & Dependencies

| ID | Task | Branch | Depends On | Est. |
| :--- | :--- | :--- | :--- | :--- |
| **T-201** | Project Plan | `develop` | T-101 | 0.25h |
| **T-301..303** | Architecture, DB Design, API Spec | `develop` | T-201 | 0.5h |
| **T-401** | Python venv & dependencies | `develop` | T-301..303 | 0.5h |
| **T-501** | Django Auth & user isolation | `feature/django-auth` | T-401 | 0.75h |
| **T-502** | Task CRUD, categories, search/filter | `feature/task-management` | T-501 | 0.75h |
| **T-503** | Kanban 3-column UI & transitions | `feature/kanban-ui` | T-502 | 0.75h |
| **T-504** | FastAI dataset, train, evaluate, export | `feature/fastai-model` | T-401 | 0.75h |
| **T-505** | Flask `/predict-priority`, `/health`, `/model-info` | `feature/flask-api` | T-504 | 0.75h |
| **T-506** | Django-Flask REST integration & fallback | `feature/ml-integration` | T-502, T-505 | 0.5h |
| **T-507** | Analytics dashboard & metrics | `feature/analytics` | T-502 | 0.5h |
| **T-601** | PostgreSQL SQL & ORM query suite | `develop` | T-502, T-506 | 0.25h |
| **T-1001** | Unit, integration, E2E QA & bug register | `develop` | T-501..T-601 | 0.75h |
| **T-1201..1401** | CI/CD, Docker Compose, Docs & v1.0.0 | `develop` / `main` | T-1001 | 0.75h |

---

## 4. Risk Register

| Risk ID | Description | Likelihood | Impact | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| **R-01** | Large pretrained FastAI weights exceed container RAM | Medium | High | Use compact FastAI AWD_LSTM (`pretrained=False`, smaller `emb_sz`/`n_hid`) trained reproducibly on synthetic dataset. |
| **R-02** | Flask ML timeout blocks task creation | Medium | High | Enforce 3s HTTP timeout in `ml_client.py` and non-blocking manual fallback (`DEC-003`). |
| **R-03** | PostgreSQL/Docker daemon absent in sandbox | High | Medium | Target PostgreSQL in `settings.py` & `docker-compose.yml`; support `DB_ENGINE=sqlite` for sandbox test execution while documenting PostgreSQL SQL/ORM queries. |
| **R-04** | Large `.pkl` model file exceeds Git limits | Medium | Medium | Ignore binaries in `.gitignore`; train model during Docker build (`ml.train`). |
| **R-05** | GitHub remote/auth missing in sandbox | High | Low | Maintain clean local commits/branches/tags and provide exact push instructions. |

---

## 5. Definition of Done (DoD)

1. Code implemented cleanly per SRS & Design docs.
2. Unit, integration, and E2E tests written and executed with real verified output.
3. Ruff linting passes (`ruff check .`).
4. No secrets or prohibited frameworks committed.
5. Continuity docs updated and committed via Conventional Commits.
