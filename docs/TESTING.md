# Testing & QA Report (`docs/TESTING.md`)

| Field | Value |
| :--- | :--- |
| **Document ID** | QA-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 10 — Quality Assurance |

---

## 1. Automated Test Execution Summary

- **Command:** `DB_ENGINE=sqlite FLASK_SKIP_MODEL_LOAD=1 .venv/bin/pytest -v`
- **Result:** **16 passed, 0 failed** (`10.06s`)
- **Linter Command:** `.venv/bin/ruff check .`
- **Linter Result:** **All checks passed (0 errors)**

| Suite | File | Cases | Verified |
| :--- | :--- | :---: | :---: |
| Authentication & Authorization | `tests/test_auth.py` | 5 | Passed |
| Task CRUD, Filters & Kanban | `tests/test_tasks.py` | 3 | Passed |
| ML Dataset, Flask & Integration | `tests/test_ml_and_flask.py` | 6 | Passed |
| Analytics & E2E Workflow | `tests/test_analytics_and_e2e.py` | 2 | Passed |

---

## 2. Live FastAI & Django-Flask Integration Verification

- **FastAI Model Training (`python -m ml.train --epochs 12`):** Exported `ml/models/priority_model.pkl` (`640 KB`, compact `AWD_LSTM` on 288 train / 72 validation synthetic demonstration rows).
- **FastAI Evaluation (`python -m ml.evaluate`):** Synthetic validation accuracy `1.0`, confusion matrix `[[24, 0, 0], [0, 24, 0], [0, 0, 24]]`, mean confidence `0.9983`. *(Synthetic demonstration dataset only; not real-world production benchmark.)*
- **Live HTTP Integration (`gunicorn flask_ml_service.app:app` + Django `predict_task_priority`):**
  - `GET /health` -> `200 OK` (`model_loaded: true`)
  - `GET /model-info` -> `200 OK`
  - Live predictions returned `HIGH` (`1.0`), `MEDIUM` (`0.9997`), and `LOW` (`0.9988`).

---

## 3. Environment Caveats (Unverified in Sandbox)

- Automated Django tests ran against `DB_ENGINE=sqlite` because neither a PostgreSQL server nor Docker daemon is present in the sandbox container. PostgreSQL migrations (`0001_initial.py`), `docker-compose.yml`, and `Dockerfile`s are ready for execution in Docker/CI.

---

## 4. Bug Register

| Bug ID | Severity | Component | Description | Status | Resolution |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **BUG-001** | Medium | Environment | Container Python lacked `ensurepip`; `apt-get` stalled on conffile prompt. | Resolved | Bootstrapped `.venv` cleanly via `--without-pip` + `get-pip.py`. |
| **BUG-002** | Medium | Git | Root vs `appuser` ownership triggered `dubious ownership`. | Resolved | Configured `safe.directory` for `/app/applet` and local git author. |
| **BUG-003** | High | ML Training | Default pretrained `AWD_LSTM` exceeded 4 GB container RAM. | Resolved | Configured compact `AWD_LSTM` (`emb_sz=64, n_hid=128, n_layers=1`, `pretrained=False`) + `torch.set_num_threads(1)`. |
| **BUG-004** | Medium | Docker Static | `DEBUG=False` in Docker would not serve CSS/JS via Gunicorn alone. | Resolved | Added `whitenoise` middleware and `collectstatic` to `django_backend/Dockerfile`. |
