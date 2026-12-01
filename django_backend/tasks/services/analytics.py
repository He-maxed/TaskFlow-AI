"""Productivity analytics computation using Django ORM aggregations."""

from django.db.models import Count, Q
from django.utils import timezone

from tasks.models import PriorityPredictionLog, Task


def get_user_analytics(user) -> dict:
    """Compute task counts, priority distribution, overdue count, and AI override stats."""
    now = timezone.now()
    user_tasks = Task.objects.filter(user=user)

    summary = user_tasks.aggregate(
        total=Count("id"),
        completed=Count("id", filter=Q(status=Task.Status.COMPLETED)),
        in_progress=Count("id", filter=Q(status=Task.Status.IN_PROGRESS)),
        pending=Count("id", filter=Q(status=Task.Status.PENDING)),
        overdue=Count(
            "id",
            filter=Q(deadline__lt=now) & ~Q(status=Task.Status.COMPLETED),
        ),
        high_priority=Count("id", filter=Q(priority=Task.Priority.HIGH)),
        medium_priority=Count("id", filter=Q(priority=Task.Priority.MEDIUM)),
        low_priority=Count("id", filter=Q(priority=Task.Priority.LOW)),
    )

    total = summary["total"] or 0
    completed = summary["completed"] or 0
    completion_rate = round((completed / total) * 100, 1) if total > 0 else 0.0

    ai_stats = PriorityPredictionLog.objects.filter(user=user).aggregate(
        total_predictions=Count("id"),
        overridden_predictions=Count("id", filter=Q(was_overridden=True)),
    )
    total_preds = ai_stats["total_predictions"] or 0
    overridden_preds = ai_stats["overridden_predictions"] or 0
    accepted_preds = total_preds - overridden_preds
    ai_acceptance_rate = round((accepted_preds / total_preds) * 100, 1) if total_preds > 0 else 0.0

    category_breakdown = list(
        user_tasks.values("category__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    return {
        "total": total,
        "completed": completed,
        "in_progress": summary["in_progress"] or 0,
        "pending": summary["pending"] or 0,
        "overdue": summary["overdue"] or 0,
        "completion_rate": completion_rate,
        "by_priority": {
            "HIGH": summary["high_priority"] or 0,
            "MEDIUM": summary["medium_priority"] or 0,
            "LOW": summary["low_priority"] or 0,
        },
        "ai_stats": {
            "total_predictions": total_preds,
            "accepted": accepted_preds,
            "overridden": overridden_preds,
            "acceptance_rate": ai_acceptance_rate,
        },
        "category_breakdown": [
            {
                "category": row["category__name"] or "Uncategorized",
                "count": row["count"],
            }
            for row in category_breakdown
        ],
    }
