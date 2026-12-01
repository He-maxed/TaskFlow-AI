"""Tests for ML dataset builder, Flask ML endpoints, and Django-Flask integration."""

from unittest.mock import Mock, patch

import pytest
import requests
from django.urls import reverse
from tasks.models import PriorityPredictionLog, Task
from tasks.services.ml_client import predict_task_priority

from flask_ml_service.app import create_app
from ml.dataset.build_dataset import build_synthetic_dataset


class FakeClassifier:
    """Deterministic stub for isolated Flask endpoint tests."""

    def __init__(self, loaded: bool = True, fail_predict: bool = False):
        self._loaded = loaded
        self._fail_predict = fail_predict

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def predict(self, description: str) -> dict:
        if self._fail_predict:
            raise RuntimeError("Simulated inference error")
        label = "HIGH" if "outage" in description.lower() else "LOW"
        return {
            "predicted_priority": label,
            "confidence": 0.91,
            "probabilities": {"LOW": 0.05, "MEDIUM": 0.04, "HIGH": 0.91},
            "model_version": "1.0.0",
        }

    def info(self) -> dict:
        return {
            "model_name": "taskflow-fastai-priority-classifier",
            "model_version": "1.0.0",
            "classes": ["LOW", "MEDIUM", "HIGH"],
            "dataset_type": "synthetic_demonstration",
            "framework": "fastai",
            "model_loaded": self._loaded,
        }


def test_synthetic_dataset_builder_balanced(tmp_path):
    csv_path = tmp_path / "synthetic.csv"
    df = build_synthetic_dataset(csv_path)
    assert csv_path.exists()
    counts = df["priority"].value_counts().to_dict()
    assert set(counts.keys()) == {"LOW", "MEDIUM", "HIGH"}
    assert all(count >= 30 for count in counts.values())


def test_flask_health_and_model_info():
    app = create_app(classifier_override=FakeClassifier(loaded=True))
    client = app.test_client()

    health = client.get("/health")
    assert health.status_code == 200
    assert health.get_json()["model_loaded"] is True

    info = client.get("/model-info")
    assert info.status_code == 200
    assert info.get_json()["classes"] == ["LOW", "MEDIUM", "HIGH"]


def test_flask_predict_priority_validation_and_success():
    app = create_app(classifier_override=FakeClassifier(loaded=True))
    client = app.test_client()

    bad_empty = client.post("/predict-priority", json={"description": "   "})
    assert bad_empty.status_code == 400

    bad_non_json = client.post("/predict-priority", data="not json")
    assert bad_non_json.status_code == 400

    ok_resp = client.post("/predict-priority", json={"description": "Database outage in prod"})
    assert ok_resp.status_code == 200
    body = ok_resp.get_json()
    assert body["predicted_priority"] == "HIGH"
    assert body["confidence"] == 0.91


def test_flask_unloaded_model_returns_503():
    app = create_app(classifier_override=FakeClassifier(loaded=False))
    client = app.test_client()

    assert client.get("/health").status_code == 503
    assert client.post("/predict-priority", json={"description": "Test"}).status_code == 503


@patch("tasks.services.ml_client.requests.post")
def test_django_ml_client_success_and_fallbacks(mock_post):
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "predicted_priority": "HIGH",
        "confidence": 0.93,
        "probabilities": {"HIGH": 0.93, "MEDIUM": 0.05, "LOW": 0.02},
        "model_version": "1.0.0",
    }
    mock_post.return_value = mock_resp

    res = predict_task_priority("Fix critical outage")
    assert res.available is True
    assert res.predicted_priority == "HIGH"

    mock_post.side_effect = requests.Timeout("timed out")
    timeout_res = predict_task_priority("Fix critical outage")
    assert timeout_res.available is False
    assert "timed out" in timeout_res.error_message.lower()

    mock_post.side_effect = None
    bad_resp = Mock()
    bad_resp.status_code = 200
    bad_resp.json.side_effect = ValueError("bad json")
    mock_post.return_value = bad_resp
    invalid_res = predict_task_priority("Fix critical outage")
    assert invalid_res.available is False


@pytest.mark.django_db
@patch("tasks.services.ml_client.requests.post")
def test_django_prediction_proxy_and_override_persistence(mock_post, auth_client, user_a):
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "predicted_priority": "MEDIUM",
        "confidence": 0.78,
        "probabilities": {"LOW": 0.1, "MEDIUM": 0.78, "HIGH": 0.12},
        "model_version": "1.0.0",
    }
    mock_post.return_value = mock_resp

    api_res = auth_client.post(
        reverse("tasks:api_predict_priority"),
        data={"description": "Review sprint backlog"},
        content_type="application/json",
    )
    assert api_res.status_code == 200
    assert api_res.json()["predicted_priority"] == "MEDIUM"

    save_res = auth_client.post(
        reverse("tasks:task_create"),
        {
            "title": "Review sprint backlog",
            "description": "Review sprint backlog",
            "status": Task.Status.PENDING,
            "priority": Task.Priority.HIGH,
            "ai_predicted_priority": "MEDIUM",
            "ai_confidence": "0.78",
            "ai_model_version": "1.0.0",
        },
    )
    assert save_res.status_code == 302
    task = Task.objects.get(user=user_a, title="Review sprint backlog")
    assert task.priority == Task.Priority.HIGH
    assert task.ai_predicted_priority == Task.Priority.MEDIUM
    assert task.ai_overridden is True

    log = PriorityPredictionLog.objects.get(task=task)
    assert log.was_overridden is True
    assert log.final_priority == Task.Priority.HIGH
