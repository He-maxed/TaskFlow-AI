# Chapter 4: Flask Microservice & FastAI Machine Learning

This chapter explains the AI side of TaskFlow AI: how text becomes a `LOW` / `MEDIUM` / `HIGH` prediction, how **Flask** serves it, and how **Django** consumes it safely.

---

## 1. Django vs Flask (Why Both Are Used Here)

| Framework | Philosophy | Role in TaskFlow AI |
| :--- | :--- | :--- |
| **Django** | "Batteries included" (ORM, Auth, Admin, CSRF, Templates, Migrations) | Main web app + database owner (`django_backend/`) |
| **Flask** | Minimalist "microframework" (only HTTP routing + JSON, bring your own tools) | Lightweight REST wrapper around the FastAI model (`flask_ml_service/`) |

**Why not run FastAI directly inside Django?**
- PyTorch + FastAI load hundreds of megabytes into memory. Keeping ML in a single dedicated Flask container (`ml-service`) keeps Django workers lean, lets ML and web scale independently, and prevents a heavy ML call from crashing web logins.

---

## 2. Inside `flask_ml_service/`

### Application Factory Pattern (`flask_ml_service/app.py`)
Instead of creating a global Flask app at import time (which would crash unit tests if the model file isn't built yet), `create_app()` builds and configures the Flask app on demand:
```python
def create_app(model_path=None, classifier_override=None, load_on_start=True) -> Flask:
    app = Flask(__name__)
    classifier = classifier_override or PriorityClassifierService(model_path=resolved_path)
    if load_on_start and classifier_override is None:
        classifier.load()
    app.extensions["classifier"] = classifier
    app.register_blueprint(ml_bp)
    return app
```
Notice `classifier_override` and `FLASK_SKIP_MODEL_LOAD=1`: tests can inject a fast fake classifier without loading PyTorch into RAM!

### Blueprints & JSON Routes (`flask_ml_service/routes/predict.py`)
A Flask **Blueprint** (`ml_bp = Blueprint("ml", __name__)`) groups related routes cleanly:
- `GET /health`: Returns `200 {"status": "healthy", "model_loaded": true}` (or `503` if the model failed to load—Docker healthchecks poll this!).
- `GET /model-info`: Returns model name, version, classes (`["LOW", "MEDIUM", "HIGH"]`), and framework (`fastai`).
- `POST /predict-priority`:
  1. Checks `classifier.is_loaded` (`503` if not loaded).
  2. Parses JSON (`request.get_json(silent=True)`), validates `description` is a non-empty string under 5,000 characters (`400` on invalid input).
  3. Calls `classifier.predict(description)` and returns `200` JSON with `predicted_priority`, `confidence`, `probabilities`, and `model_version`.

---

## 3. Machine Learning Pipeline (`ml/`)

### Step 1: Dataset (`ml/dataset/build_dataset.py`)
Deep learning needs labeled `(text, priority)` pairs. Because this project has no external user dataset, `build_synthetic_dataset()` generates a balanced synthetic demonstration CSV (`LOW`, `MEDIUM`, `HIGH`) with varied phrasing around outages/security incidents (`HIGH`), sprint features/reviews (`MEDIUM`), and cleanups/backlog ideas (`LOW`).
> **Important:** Metrics from this dataset prove end-to-end ML pipeline mechanics, not real-world enterprise generalization.

### Step 2: Training (`ml/train.py`)
Let's trace `train_priority_model()` step by step:
1. **CPU Thread Cap:** `torch.set_num_threads(1)` avoids multi-core thread contention and memory spikes inside small containers.
2. **Stratified Train/Validation Split:**
   `train_test_split(..., test_size=0.2, stratify=df["priority"])` keeps `80%` for learning and `20%` held out for testing, ensuring every priority class has the same proportion in both sets.
3. **Tokenization & DataLoaders (`TextDataLoaders.from_df`):**
   Computers can't read English strings directly. FastAI splits sentences into word/subword tokens, builds a vocabulary mapping each token to an integer ID (`"outage" -> 42`), and batches rows (`bs=16`).
4. **Model Architecture (`AWD_LSTM`):**
   An **LSTM (Long Short-Term Memory)** recurrent neural network reads tokens sequentially and remembers context across a sentence:
   ```python
   config = awd_lstm_clas_config.copy()
   config.update({"emb_sz": 64, "n_hid": 128, "n_layers": 1})
   learn = text_classifier_learner(dls, AWD_LSTM, pretrained=False, config=config, ...)
   ```
   - `emb_sz=64`: Each word becomes a 64-number vector capturing meaning.
   - `n_hid=128, n_layers=1`: Compact 1-layer recurrent memory sized cleanly (~640 KB `.pkl`) instead of a 105 MB pretrained Wikipedia model.
5. **1cycle Training (`learn.fit_one_cycle(epochs, 1e-2)`):**
   Runs multiple passes (`epochs`) over the training data, automatically ramping the learning rate up then smoothly down (the "1cycle" policy) for fast, stable convergence.
6. **Export (`learn.export(model_path)`):**
   Saves **both** the trained neural network weights **and** the exact text tokenizer vocabulary into `ml/models/priority_model.pkl`, plus training metrics into `ml/models/model_metadata.json`.

### Step 3: Evaluation (`ml/evaluate.py`)
Loads `priority_model.pkl` with `load_learner()`, runs inference on every `is_valid=True` row, and computes:
- **Confusion Matrix** (rows = true priority, columns = predicted priority)
- **Precision, Recall, F1-score** (`sklearn.metrics.classification_report`)
- Saves everything to `ml/models/evaluation_report.json`.

### Step 4: Serving (`flask_ml_service/services/classifier.py`)
`PriorityClassifierService.predict(description)` calls `self.learner.predict(description.strip())`, returning:
- `pred_class`: Top priority (`"HIGH"`, `"MEDIUM"`, or `"LOW"`)
- `probs`: Softmax probability vector summing to `1.0`, zipped with `self.learner.dls.vocab[1]` into `{"HIGH": ..., "MEDIUM": ..., "LOW": ...}`.

Notice also the `try: from fastai.learner import load_learner except ImportError:` guard: on architectures without PyTorch wheels (such as 32-bit Windows), Flask won't crash on import—it cleanly reports `model_loaded: false`.

---

## 4. Resilient Django -> Flask Integration (`tasks/services/ml_client.py`)

Never trust another network service to always be fast or online! Look at `predict_task_priority(description)`:
1. Uses `requests.post(url, json={"description": cleaned}, timeout=settings.ML_SERVICE_TIMEOUT)` (**3-second timeout** so a hung ML container never freezes Django!).
2. Catches `requests.Timeout`, `requests.RequestException`, non-200 HTTP codes, and malformed JSON.
3. Always returns a structured `@dataclass` `PredictionResult(available=False, error_message=...)` instead of crashing the web request with HTTP 500—users can still create tasks and choose priority manually!

---

**Next:** [Chapter 5: Testing, Linting, Docker, CI/CD & Multi-Platform Releases ->](05_TESTING_LINTING_DOCKER_AND_CICD.md)
