"""Shared Pytest configuration and fixtures for TaskFlow AI."""

import os

import pytest


def pytest_configure():
    """Ensure test environment defaults before Django initializes."""
    os.environ.setdefault("DB_ENGINE", "sqlite")
    os.environ.setdefault("FLASK_SKIP_MODEL_LOAD", "1")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")


@pytest.fixture
def user_a(db):
    from django.contrib.auth.models import User

    return User.objects.create_user(
        username="alice",
        email="alice@example.com",
        password="StrongPassword!123",
    )


@pytest.fixture
def user_b(db):
    from django.contrib.auth.models import User

    return User.objects.create_user(
        username="bob",
        email="bob@example.com",
        password="StrongPassword!456",
    )


@pytest.fixture
def auth_client(client, user_a):
    client.force_login(user_a)
    return client


@pytest.fixture
def sample_category(user_a):
    from tasks.models import Category

    return Category.objects.create(user=user_a, name="Engineering", color="primary")
