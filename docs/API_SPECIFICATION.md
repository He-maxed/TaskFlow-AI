# API Specification (`docs/API_SPECIFICATION.md`)

| Field | Value |
| :--- | :--- |
| **Document ID** | API-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 3 — System Design |

---

## 1. Flask ML Microservice (`http://ml-service:5001`)

- **`GET /health`**: `200 OK` `{"status": "healthy", "model_loaded": true, "service": "taskflow-ml-service"}` (or `503` if unloaded).
- **`GET /model-info`**: `200 OK` `{"model_name": "taskflow-fastai-priority-classifier", "model_version": "1.0.0", "classes": ["LOW", "MEDIUM", "HIGH"], "dataset_type": "synthetic_demonstration", "framework": "fastai", "model_loaded": true}`.
- **`POST /predict-priority`**:
  - Request: `{"description": "..."}` (non-empty string, <= 5000 chars).
  - `200 OK`: `{"predicted_priority": "HIGH", "confidence": 0.94, "probabilities": {"LOW": 0.02, "MEDIUM": 0.04, "HIGH": 0.94}, "model_version": "1.0.0"}`
  - `400 Bad Request` on invalid JSON/missing description; `503` if model unloaded.

---

## 2. Django REST Framework (`/api/`)

All `/api/` routes require session authentication (`IsAuthenticated`) and enforce user ownership.

- `GET/POST /api/tasks/` — List/filter or create tasks
- `GET/PATCH/DELETE /api/tasks/{id}/` — Retrieve, update (e.g., Kanban status), or delete task
- `POST /api/predict-priority/` — Proxy prediction to Flask (`503` with non-blocking error if ML service unavailable)
- `GET /api/analytics/` — JSON productivity summary
- `GET /health/` — Django + DB health probe
