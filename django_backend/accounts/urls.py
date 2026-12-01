"""URL patterns for accounts app."""

from django.urls import path

from .views import TaskFlowLoginView, TaskFlowLogoutView, register_view

app_name = "accounts"

urlpatterns = [
    path("register/", register_view, name="register"),
    path("login/", TaskFlowLoginView.as_view(), name="login"),
    path("logout/", TaskFlowLogoutView.as_view(), name="logout"),
]
