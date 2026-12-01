"""Unit and security tests for authentication and user task isolation."""

import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from tasks.models import Task


@pytest.mark.django_db
def test_user_registration_success(client):
    response = client.post(
        reverse("accounts:register"),
        {
            "username": "newuser",
            "email": "newuser@example.com",
            "password1": "ComplexPass!987",
            "password2": "ComplexPass!987",
        },
    )
    assert response.status_code == 302
    assert User.objects.filter(username="newuser").exists()


@pytest.mark.django_db
def test_registration_rejects_weak_password(client):
    response = client.post(
        reverse("accounts:register"),
        {
            "username": "weakuser",
            "email": "weak@example.com",
            "password1": "12345",
            "password2": "12345",
        },
    )
    assert response.status_code == 200
    assert not User.objects.filter(username="weakuser").exists()


@pytest.mark.django_db
def test_registration_rejects_duplicate_email(client, user_a):
    response = client.post(
        reverse("accounts:register"),
        {
            "username": "alice2",
            "email": "ALICE@example.com",
            "password1": "ComplexPass!987",
            "password2": "ComplexPass!987",
        },
    )
    assert response.status_code == 200
    assert not User.objects.filter(username="alice2").exists()


@pytest.mark.django_db
def test_unauthenticated_access_redirects_to_login(client):
    for route_name in ("tasks:task_list", "tasks:kanban_board", "tasks:analytics"):
        resp = client.get(reverse(route_name))
        assert resp.status_code == 302
        assert "/accounts/login/" in resp.url


@pytest.mark.django_db
def test_user_cannot_access_other_users_task(client, user_a, user_b):
    task_a = Task.objects.create(user=user_a, title="Secret Alice Task")
    client.force_login(user_b)

    detail_resp = client.get(reverse("tasks:task_detail", kwargs={"pk": task_a.pk}))
    assert detail_resp.status_code == 404

    api_resp = client.patch(
        reverse("tasks:api-task-detail", kwargs={"pk": task_a.pk}),
        data={"status": Task.Status.COMPLETED},
        content_type="application/json",
    )
    assert api_resp.status_code == 404
    task_a.refresh_from_db()
    assert task_a.status == Task.Status.PENDING
