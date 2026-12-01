"""Evaluate the exported FastAI task priority model on the held-out validation split."""

import json
from pathlib import Path

import pandas as pd
from fastai.learner import load_learner
from sklearn.metrics import classification_report, confusion_matrix

from ml.train import DEFAULT_MODEL_PATH, MODEL_DIR, SPLIT_PATH

REPORT_PATH = MODEL_DIR / "evaluation_report.json"


def evaluate_model(
    model_path: Path = DEFAULT_MODEL_PATH,
    split_path: Path = SPLIT_PATH,
) -> dict:
    """Load exported FastAI learner and compute confusion matrix, precision, recall, and F1."""
    if not model_path.exists():
        raise FileNotFoundError(f"Trained model not found at {model_path}")
    if not split_path.exists():
        raise FileNotFoundError(f"Dataset split not found at {split_path}")

    learn = load_learner(model_path)
    df = pd.read_csv(split_path)
    valid_df = df[df["is_valid"] == True].copy()  # noqa: E712

    labels = ["LOW", "MEDIUM", "HIGH"]
    y_true = valid_df["priority"].tolist()
    y_pred = []
    confidences = []

    for text in valid_df["text"].tolist():
        pred_class, pred_idx, probs = learn.predict(text)
        y_pred.append(str(pred_class))
        confidences.append(float(probs[pred_idx]))

    cm = confusion_matrix(y_true, y_pred, labels=labels)
    report = classification_report(y_true, y_pred, labels=labels, output_dict=True, zero_division=0)

    evaluation = {
        "dataset_type": "synthetic_demonstration",
        "note": "Metrics reflect synthetic demonstration validation split, not production data.",
        "validation_count": len(y_true),
        "labels": labels,
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
        "mean_confidence": round(sum(confidences) / len(confidences), 4) if confidences else 0.0,
    }
    REPORT_PATH.write_text(json.dumps(evaluation, indent=2))
    return evaluation


if __name__ == "__main__":
    summary = evaluate_model()
    print(json.dumps(summary, indent=2))
