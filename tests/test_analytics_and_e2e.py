"""Analytics unit tests and full end-to-end user journey tests."""

from datetime import timedelta
from unittest.mock import Mock, patch

import pytest
from django.urls import reverse
from django.utils import timezone
from tasks.models import PriorityPredictionLog, Task
from tasks.services.analytics import get_user_analytics


@pytest.mark.django_db
def test_analytics_calculations(user_a):
    now = timezone.now()
    Task.objects.create(
        user=user_a,
        title="Completed 1",
        status=Task.Status.COMPLETED,
        priority=Task.Priority.HIGH,
        deadline=now - timedelta(days=2),
    )
    Task.objects.create(
        user=user_a,
        title="Overdue Pending",
        status=Task.Status.PENDING,
        priority=Task.Priority.HIGH,
        deadline=now - timedelta(hours=3),
    )
    Task.objects.create(
        user=user_a,
        title="Future In Progress",
        status=Task.Status.IN_PROGRESS,
        priority=Task.Priority.LOW,
        deadline=now + timedelta(days=3),
    )
    PriorityPredictionLog.objects.create(
        user=user_a,
        input_description="Test",
        predicted_priority="HIGH",
        confidence_score=0.9,
        final_priority="HIGH",
        was_overridden=False,
    )

    stats = get_user_analytics(user_a)
    assert stats["total"] == 3
    assert stats["completed"] == 1
    assert stats["pending"] == 1
    assert stats["in_progress"] == 1
    assert stats["overdue"] == 1
    assert stats["by_priority"] == {"HIGH": 2, "MEDIUM": 0, "LOW": 1}
    assert stats["completion_rate"] == 33.3
    assert stats["ai_stats"]["acceptance_rate"] == 100.0


@pytest.mark.django_db
@patch("tasks.services.ml_client.requests.post")
def test_end_to_end_user_workflow(mock_post, client):
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "predicted_priority": "HIGH",
        "confidence": 0.95,
        "probabilities": {"LOW": 0.01, "MEDIUM": 0.04, "HIGH": 0.95},
        "model_version": "1.0.0",
    }
    mock_post.return_value = mock_resp

    reg_resp = client.post(
        reverse("accounts:register"),
        {
            "username": "e2e_user",
            "email": "e2e@example.com",
            "password1": "SecurePass!2026",
            "password2": "SecurePass!2026",
        },
    )
    assert reg_resp.status_code == 302

    pred_resp = client.post(
        reverse("tasks:api_predict_priority"),
        data={"description": "Critical production server down"},
        content_type="application/json",
    )
    assert pred_resp.status_code == 200
    assert pred_resp.json()["predicted_priority"] == "HIGH"

    create_resp = client.post(
        reverse("tasks:task_create"),
        {
            "title": "Restore production server",
            "description": "Critical production server down",
            "status": Task.Status.PENDING,
            "priority": Task.Priority.HIGH,
            "ai_predicted_priority": "HIGH",
            "ai_confidence": "0.95",
            "ai_model_version": "1.0.0",
        },
    )
    assert create_resp.status_code == 302
    task = Task.objects.get(title="Restore production server")

    kanban_patch = client.patch(
        reverse("tasks:api-task-detail", kwargs={"pk": task.pk}),
        data={"status": Task.Status.COMPLETED},
        content_type="application/json",
    )
    assert kanban_patch.status_code == 200

    analytics_resp = client.get(reverse("tasks:analytics"))
    assert analytics_resp.status_code == 200
    assert analytics_resp.context["stats"]["total"] == 1
    assert analytics_resp.context["stats"]["completed"] == 1
