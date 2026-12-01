# Architectural & Process Decisions Log (DECISIONS.md)

---

### DEC-001: Cross-Platform Continuity & Strict SDLC Governance
- **Date:** 2026-12-01
- **Context:** TaskFlow AI must remain transferable across AI coding assistants without conversation history.
- **Decision:** Maintain root-level continuity files and `docs/SESSION_LOG.md`, `docs/RESUME_PROMPT.md`.
- **Reason:** Enables 2–5 minute cold-start onboarding across tools.

### DEC-002: Synthetic Demonstration Dataset Strategy for FastAI Classifier
- **Date:** 2026-12-01
- **Context:** No proprietary task dataset was provided.
- **Decision:** Use a balanced synthetic demonstration dataset (`ml/dataset/build_dataset.py`) and explicitly distinguish synthetic validation metrics from real-world production accuracy.

### DEC-003: Non-Blocking Fallback for ML Microservice Failures
- **Date:** 2026-12-01
- **Context:** Flask inference calls could time out or fail while Redis/Celery are prohibited.
- **Decision:** Enforce a 3-second HTTP timeout in `tasks/services/ml_client.py` and allow manual priority selection without blocking task persistence.

### DEC-004: Build-Time Training & Git-Ignored Model Binaries
- **Date:** 2026-12-01
- **Context:** Avoid committing `.pkl`/`.csv` artifacts to Git.
- **Decision:** Ignore `ml/models/*.pkl` and `*.csv` in `.gitignore`; generate `priority_model.pkl` deterministically via `python -m ml.train` during local setup or `flask_ml_service/Dockerfile` build.

### DEC-005: Compact FastAI AWD_LSTM Architecture for Resource-Constrained Containers
- **Date:** 2026-12-01
- **Context:** Default pretrained `AWD_LSTM` exceeded the 4 GB container RAM/tmpfs budget (`BUG-003`).
- **Decision:** Configure `text_classifier_learner` with `AWD_LSTM` (`pretrained=False`, `emb_sz=64`, `n_hid=128`, `n_layers=1`) and `torch.set_num_threads(1)`, producing a 640 KB exported learner trained in ~20s within <400 MB RSS.

### DEC-006: WhiteNoise Static Serving in Django Container
- **Date:** 2026-12-01
- **Context:** Production `DJANGO_DEBUG=False` under Gunicorn requires static file middleware without introducing Nginx/Kubernetes.
- **Decision:** Enable `whitenoise.middleware.WhiteNoiseMiddleware` and run `collectstatic` in `django_backend/Dockerfile`.
