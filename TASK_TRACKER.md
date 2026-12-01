# Task Tracker (`TASK_TRACKER.md`)

**Legend:**
- `[ ]` Not started | `[~]` In progress | `[x]` Completed and verified | `[!]` Blocked | `[?]` Implemented but unverified

---

## Stage 0 & Repository Setup
- [x] **T-000:** Initialize local Git repository (`main`, `develop`), `.gitignore`, `README.md` (`dc485c4` / `63457e8`)
- [x] **T-001:** Establish cross-platform AI continuity system (`PROJECT_HANDOVER.md`, `PROJECT_STATE.md`, `TASK_TRACKER.md`, `DECISIONS.md`, `CHANGELOG.md`, `docs/SESSION_LOG.md`, `docs/RESUME_PROMPT.md`)
- [!] **T-002:** Configure GitHub remote and push branches/tags *(Blocked: GitHub remote/auth not configured in workspace)*

## Stages 1–4 — Requirements, Planning, Design & Environment
- [x] **T-101:** Stage 1 SRS (`docs/SRS.md`)
- [x] **T-201:** Stage 2 Project Plan (`docs/PROJECT_PLAN.md`)
- [x] **T-301..303:** Stage 3 Architecture, DB Design, API Spec (`docs/ARCHITECTURE.md`, `docs/DATABASE_DESIGN.md`, `docs/API_SPECIFICATION.md`)
- [x] **T-401:** Stage 4 Python `.venv`, `requirements.txt`, `.env.example`, `pyproject.toml` (all deps installed & verified)

## Stage 5–9 — Implementation (Feature Branches Merged to `develop`)
- [x] **T-501:** Authentication & user isolation (`feature/django-auth`) — verified via `tests/test_auth.py`
- [x] **T-502:** Task & Category CRUD, search, filtering (`feature/task-management`) — verified via `tests/test_tasks.py`
- [x] **T-503:** Kanban 3-column UI & transitions (`feature/kanban-ui`) — verified via `tests/test_tasks.py`
- [x] **T-504:** FastAI synthetic dataset, training & evaluation (`feature/fastai-model`) — executed `ml.train` & `ml.evaluate`
- [x] **T-505:** Flask ML microservice endpoints (`feature/flask-api`) — verified via `tests/test_ml_and_flask.py` + live Gunicorn check
- [x] **T-506:** Django-Flask integration & fallback (`feature/ml-integration`) — verified via unit mocks + live HTTP test
- [x] **T-507:** Analytics dashboard (`feature/analytics`) — verified via `tests/test_analytics_and_e2e.py`
- [x] **T-601:** PostgreSQL schema, `0001_initial.py` migration, and SQL/ORM reference (`docs/SQL_QUERIES.md`)

## Stages 10–14 — QA, CI/CD, Containerization & Release
- [x] **T-1001:** Ruff (`All checks passed!`) & Pytest (`16 passed` on SQLite test mode) + `docs/TESTING.md`
- [x] **T-1201:** GitHub Actions CI & CD workflows (`.github/workflows/ci.yml`, `cd.yml`)
- [?] **T-1301:** Dockerfiles, `docker-compose.yml`, `docs/DEPLOYMENT.md` *(Implemented; live `docker compose up` & PostgreSQL server unverified because Docker/Postgres daemon not available in sandbox)*
- [x] **T-1401:** Final documentation, `develop` -> `main` merge, and `v1.0.0` release tag
