"""Django template views for task management and categories."""

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CategoryForm, TaskForm
from .models import Category, PriorityPredictionLog, Task
from .services.analytics import get_user_analytics

logger = logging.getLogger(__name__)


def _apply_task_filters(queryset, params):
    """Apply keyword search and structured filters to a user-scoped task queryset."""
    q = params.get("q", "").strip()
    if q:
        queryset = queryset.filter(Q(title__icontains=q) | Q(description__icontains=q))

    status_filter = params.get("status", "").strip()
    if status_filter in dict(Task.Status.choices):
        queryset = queryset.filter(status=status_filter)

    priority_filter = params.get("priority", "").strip()
    if priority_filter in dict(Task.Priority.choices):
        queryset = queryset.filter(priority=priority_filter)

    category_id = params.get("category", "").strip()
    if category_id.isdigit():
        queryset = queryset.filter(category_id=int(category_id))

    if params.get("overdue") == "1":
        queryset = queryset.filter(deadline__lt=timezone.now()).exclude(
            status=Task.Status.COMPLETED
        )

    return queryset


def _save_task_with_prediction_log(form, user) -> Task:
    """Persist task and AI prediction audit trail atomically."""
    with transaction.atomic():
        task = form.save(commit=False)
        task.user = user

        predicted = (form.cleaned_data.get("ai_predicted_priority") or "").strip().upper()
        confidence = form.cleaned_data.get("ai_confidence")
        model_version = (form.cleaned_data.get("ai_model_version") or "1.0.0").strip()

        if predicted in dict(Task.Priority.choices) and confidence is not None:
            overridden = predicted != task.priority
            task.ai_predicted_priority = predicted
            task.ai_confidence = float(confidence)
            task.ai_overridden = overridden
            task.save()

            PriorityPredictionLog.objects.create(
                task=task,
                user=user,
                input_description=task.description or task.title,
                predicted_priority=predicted,
                confidence_score=float(confidence),
                final_priority=task.priority,
                was_overridden=overridden,
                model_version=model_version,
            )
        else:
            task.save()

    return task


@login_required
def task_list_view(request):
    """Display searchable and filterable task list for the authenticated user."""
    base_qs = Task.objects.filter(user=request.user).select_related("category")
    tasks = _apply_task_filters(base_qs, request.GET)
    categories = Category.objects.filter(user=request.user)

    return render(
        request,
        "tasks/task_list.html",
        {
            "tasks": tasks,
            "categories": categories,
            "status_choices": Task.Status.choices,
            "priority_choices": Task.Priority.choices,
            "filters": request.GET,
        },
    )


@login_required
def task_detail_view(request, pk: int):
    """View details and prediction history of a user's task."""
    task = get_object_or_404(Task.objects.select_related("category"), pk=pk, user=request.user)
    prediction_logs = task.prediction_logs.all()[:5]
    return render(
        request,
        "tasks/task_detail.html",
        {"task": task, "prediction_logs": prediction_logs},
    )


@login_required
def task_create_view(request):
    """Create a new task."""
    if request.method == "POST":
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = _save_task_with_prediction_log(form, request.user)
            logger.info("User %s created task %s", request.user.username, task.pk)
            messages.success(request, f"Task '{task.title}' created.")
            return redirect("tasks:task_list")
    else:
        form = TaskForm(user=request.user)

    return render(request, "tasks/task_form.html", {"form": form, "mode": "Create"})


@login_required
def task_edit_view(request, pk: int):
    """Edit an existing user-owned task."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task, user=request.user)
        if form.is_valid():
            task = _save_task_with_prediction_log(form, request.user)
            logger.info("User %s updated task %s", request.user.username, task.pk)
            messages.success(request, f"Task '{task.title}' updated.")
            return redirect("tasks:task_detail", pk=task.pk)
    else:
        form = TaskForm(
            instance=task,
            user=request.user,
            initial={
                "ai_predicted_priority": task.ai_predicted_priority or "",
                "ai_confidence": task.ai_confidence,
            },
        )

    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "task": task, "mode": "Edit"},
    )


@login_required
@require_POST
def task_delete_view(request, pk: int):
    """Delete a user-owned task."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    title = task.title
    task.delete()
    logger.info("User %s deleted task %s", request.user.username, pk)
    messages.success(request, f"Task '{title}' deleted.")
    return redirect("tasks:task_list")


@login_required
def category_list_view(request):
    """Manage user-defined categories."""
    categories = Category.objects.filter(user=request.user)
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"].strip()
            if Category.objects.filter(user=request.user, name__iexact=name).exists():
                form.add_error("name", "You already have a category with this name.")
            else:
                category = form.save(commit=False)
                category.user = request.user
                category.name = name
                category.save()
                messages.success(request, f"Category '{category.name}' added.")
                return redirect("tasks:category_list")
    else:
        form = CategoryForm()

    return render(
        request,
        "tasks/category_list.html",
        {"categories": categories, "form": form},
    )


@login_required
@require_POST
def category_delete_view(request, pk: int):
    """Delete a user-owned category."""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    category.delete()
    messages.success(request, f"Category '{category.name}' deleted.")
    return redirect("tasks:category_list")


@login_required
def kanban_board_view(request):
    """Render 3-column Kanban board (Pending, In Progress, Completed)."""
    user_tasks = Task.objects.filter(user=request.user).select_related("category")
    columns = [
        {
            "key": Task.Status.PENDING,
            "label": "Pending",
            "badge_class": "bg-secondary",
            "tasks": user_tasks.filter(status=Task.Status.PENDING),
        },
        {
            "key": Task.Status.IN_PROGRESS,
            "label": "In Progress",
            "badge_class": "bg-primary",
            "tasks": user_tasks.filter(status=Task.Status.IN_PROGRESS),
        },
        {
            "key": Task.Status.COMPLETED,
            "label": "Completed",
            "badge_class": "bg-success",
            "tasks": user_tasks.filter(status=Task.Status.COMPLETED),
        },
    ]
    return render(request, "tasks/kanban.html", {"columns": columns})


@login_required
def analytics_view(request):
    """Render productivity analytics dashboard."""
    stats = get_user_analytics(request.user)
    return render(request, "tasks/analytics.html", {"stats": stats})
