"""Tests for Task CRUD, search/filtering, overdue logic, and Kanban board."""

from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from tasks.models import Task


@pytest.mark.django_db
def test_create_edit_delete_task(auth_client, user_a, sample_category):
    create_resp = auth_client.post(
        reverse("tasks:task_create"),
        {
            "title": "Deploy database migrations",
            "description": "Run schema migrations before release",
            "category": sample_category.id,
            "status": Task.Status.PENDING,
            "priority": Task.Priority.HIGH,
        },
    )
    assert create_resp.status_code == 302
    task = Task.objects.get(user=user_a, title="Deploy database migrations")
    assert task.category == sample_category

    edit_resp = auth_client.post(
        reverse("tasks:task_edit", kwargs={"pk": task.pk}),
        {
            "title": "Deploy database migrations v2",
            "description": "Updated description",
            "category": sample_category.id,
            "status": Task.Status.IN_PROGRESS,
            "priority": Task.Priority.MEDIUM,
        },
    )
    assert edit_resp.status_code == 302
    task.refresh_from_db()
    assert task.title == "Deploy database migrations v2"
    assert task.status == Task.Status.IN_PROGRESS

    del_resp = auth_client.post(reverse("tasks:task_delete", kwargs={"pk": task.pk}))
    assert del_resp.status_code == 302
    assert not Task.objects.filter(pk=task.pk).exists()


@pytest.mark.django_db
def test_task_search_and_filters(auth_client, user_a, sample_category):
    past = timezone.now() - timedelta(days=1)
    future = timezone.now() + timedelta(days=2)
    Task.objects.create(
        user=user_a,
        title="Fix urgent outage",
        description="Production API failing",
        category=sample_category,
        status=Task.Status.PENDING,
        priority=Task.Priority.HIGH,
        deadline=past,
    )
    Task.objects.create(
        user=user_a,
        title="Tidy CSS spacing",
        description="Minor polish",
        status=Task.Status.COMPLETED,
        priority=Task.Priority.LOW,
        deadline=future,
    )

    resp_q = auth_client.get(reverse("tasks:task_list"), {"q": "outage"})
    assert len(resp_q.context["tasks"]) == 1

    resp_overdue = auth_client.get(reverse("tasks:task_list"), {"overdue": "1"})
    assert len(resp_overdue.context["tasks"]) == 1
    assert resp_overdue.context["tasks"][0].is_overdue is True


@pytest.mark.django_db
def test_kanban_board_and_api_status_update(auth_client, user_a):
    task = Task.objects.create(user=user_a, title="Kanban Card", status=Task.Status.PENDING)
    board_resp = auth_client.get(reverse("tasks:kanban_board"))
    assert board_resp.status_code == 200
    assert b"Kanban Card" in board_resp.content

    patch_resp = auth_client.patch(
        reverse("tasks:api-task-detail", kwargs={"pk": task.pk}),
        data={"status": Task.Status.IN_PROGRESS},
        content_type="application/json",
    )
    assert patch_resp.status_code == 200
    task.refresh_from_db()
    assert task.status == Task.Status.IN_PROGRESS
