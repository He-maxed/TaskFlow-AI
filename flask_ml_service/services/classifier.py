"""FastAI model loader and inference wrapper for the Flask ML microservice."""

import json
import logging
from pathlib import Path
from typing import Optional

try:
    from fastai.learner import load_learner
except ImportError:  # pragma: no cover - e.g. 32-bit Windows without PyTorch wheels
    load_learner = None

logger = logging.getLogger(__name__)

DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parents[2] / "ml" / "models" / "priority_model.pkl"
)
DEFAULT_METADATA_PATH = (
    Path(__file__).resolve().parents[2] / "ml" / "models" / "model_metadata.json"
)


class PriorityClassifierService:
    """Loads an exported FastAI learner and executes priority inference."""

    def __init__(self, model_path: Optional[Path] = None):
        self.model_path = Path(model_path) if model_path else DEFAULT_MODEL_PATH
        self.learner = None
        self.model_version = "1.0.0"
        self.classes = ["LOW", "MEDIUM", "HIGH"]
        self.dataset_type = "synthetic_demonstration"

    def load(self) -> bool:
        """Load the FastAI model from disk. Returns True on success."""
        if load_learner is None:
            logger.warning("FastAI/PyTorch not installed in this runtime; local ML disabled.")
            self.learner = None
            return False

        if not self.model_path.exists():
            logger.error("Model file missing at %s", self.model_path)
            self.learner = None
            return False

        try:
            self.learner = load_learner(self.model_path)
            if DEFAULT_METADATA_PATH.exists():
                meta = json.loads(DEFAULT_METADATA_PATH.read_text())
                self.model_version = meta.get("model_version", "1.0.0")
                self.classes = meta.get("classes", self.classes)
                self.dataset_type = meta.get("dataset_type", "synthetic_demonstration")
            logger.info("Loaded FastAI priority model from %s", self.model_path)
            return True
        except Exception as exc:
            logger.exception("Failed to load FastAI model: %s", exc)
            self.learner = None
            return False

    @property
    def is_loaded(self) -> bool:
        return self.learner is not None

    def predict(self, description: str) -> dict:
        """Predict task priority and per-class confidence probabilities."""
        if not self.is_loaded:
            raise RuntimeError("ML model is not loaded.")

        pred_class, pred_idx, probs = self.learner.predict(description.strip())
        vocab = list(self.learner.dls.vocab[1])
        prob_map = {str(label): round(float(probs[i]), 4) for i, label in enumerate(vocab)}

        return {
            "predicted_priority": str(pred_class),
            "confidence": round(float(probs[pred_idx]), 4),
            "probabilities": prob_map,
            "model_version": self.model_version,
        }

    def info(self) -> dict:
        """Return model metadata."""
        return {
            "model_name": "taskflow-fastai-priority-classifier",
            "model_version": self.model_version,
            "classes": self.classes,
            "dataset_type": self.dataset_type,
            "framework": "fastai",
            "model_loaded": self.is_loaded,
        }
