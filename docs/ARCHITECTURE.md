# System Architecture (`docs/ARCHITECTURE.md`)

| Field | Value |
| :--- | :--- |
| **Document ID** | ARCH-TASKFLOW-001 |
| **Version** | 1.0 |
| **Date** | 2026-12-01 |
| **SDLC Stage** | Stage 3 — System Design |

---

## 1. High-Level Architecture

```text
+--------------------+         HTTP / HTML + JSON          +---------------------------+
|   Client Browser   | <---------------------------------> |   Django Core Backend     |
| (Bootstrap 5 / JS) |                                     |  (Templates + DRF APIs)   |
+--------------------+                                     +-------------+-------------+
                                                                         |
                                        +--------------------------------+--------------------------------+
                                        | SQL (Django ORM / psycopg)                                      | HTTP / JSON (timeout=3s)
                                        v                                                                 v
                           +-------------------------+                                       +-------------------------+
                           |   PostgreSQL Database   |                                       |  Flask ML Microservice  |
                           | (Users, Tasks, Logs)    |                                       |   (FastAI Text Model)   |
                           +-------------------------+                                       +-------------------------+
```

---

## 2. Low-Level Component Diagram

```text
django_backend/
├── config/          -> settings, root URL routing, WSGI/ASGI, /health/
├── accounts/        -> registration, login/logout views, password validation
├── tasks/
│   ├── models.py    -> Category, Task, PriorityPredictionLog
│   ├── services/    -> ml_client.py (Flask HTTP + fallback), analytics.py (ORM aggregations)
│   ├── views.py     -> HTML views (list, detail, create/edit/delete, kanban, analytics)
│   ├── api_views.py -> DRF endpoints (Kanban PATCH, AI predict proxy, task API)
│   └── serializers.py
├── templates/       -> base.html, accounts/, tasks/
└── static/          -> css/app.css, js/kanban.js, js/priority_predict.js

flask_ml_service/
├── app.py           -> Flask factory, logging, error handlers
├── routes/predict.py -> /predict-priority, /health, /model-info
└── services/classifier.py -> FastAI model loader + inference
```

---

## 3. UML Use-Case & Sequence Flow

```text
User -> [Register / Login] -> [Manage Tasks / Kanban / Analytics]
                           -> [Predict Priority] ---> Django ml_client ---> Flask /predict-priority ---> FastAI
```

**Fallback Flow:** If Flask times out (>3s), returns 5xx, or returns malformed JSON, `ml_client.py` logs the warning and returns `available=False`, allowing manual priority selection without blocking task persistence.
