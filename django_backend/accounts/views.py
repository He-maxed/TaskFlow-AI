"""Views for user registration, login, and logout."""

import logging

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render

from .forms import RegisterForm, StyledAuthenticationForm

logger = logging.getLogger(__name__)


def register_view(request):
    """Register a new user account and log them in."""
    if request.user.is_authenticated:
        return redirect("tasks:task_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            logger.info("New user registered: %s", user.username)
            messages.success(request, "Welcome to TaskFlow AI! Your account has been created.")
            return redirect("tasks:task_list")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


class TaskFlowLoginView(LoginView):
    """Custom login view with Bootstrap-styled form."""

    template_name = "accounts/login.html"
    authentication_form = StyledAuthenticationForm
    redirect_authenticated_user = True


class TaskFlowLogoutView(LogoutView):
    """Logout view redirecting to login page."""

    next_page = "accounts:login"
