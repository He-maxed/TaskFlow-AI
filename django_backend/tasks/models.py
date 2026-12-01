"""Database models for TaskFlow AI."""

from django.conf import settings
from django.db import models
from django.utils import timezone


class Category(models.Model):
    """User-defined task category."""

    COLOR_CHOICES = [
        ("primary", "Blue"),
        ("secondary", "Gray"),
        ("success", "Green"),
        ("danger", "Red"),
        ("warning", "Yellow"),
        ("info", "Cyan"),
        ("dark", "Dark"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories",
    )
    name = models.CharField(max_length=60)
    color = models.CharField(max_length=20, choices=COLOR_CHOICES, default="secondary")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "name"],
                name="unique_category_per_user",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Task(models.Model):
    """Core task entity with AI priority recommendation metadata."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    deadline = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    ai_predicted_priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        null=True,
        blank=True,
    )
    ai_confidence = models.FloatField(null=True, blank=True)
    ai_overridden = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"], name="idx_task_user_status"),
            models.Index(fields=["user", "priority"], name="idx_task_user_priority"),
            models.Index(fields=["user", "deadline"], name="idx_task_user_deadline"),
        ]

    @property
    def is_overdue(self) -> bool:
        """Return True if deadline has passed and task is not completed."""
        return bool(
            self.deadline
            and self.status != self.Status.COMPLETED
            and self.deadline < timezone.now()
        )

    def __str__(self) -> str:
        return f"{self.title} ({self.priority})"


class PriorityPredictionLog(models.Model):
    """Audit trail of AI priority predictions and user override decisions."""

    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="prediction_logs",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="prediction_logs",
    )
    input_description = models.TextField()
    predicted_priority = models.CharField(max_length=10, choices=Task.Priority.choices)
    confidence_score = models.FloatField()
    final_priority = models.CharField(max_length=10, choices=Task.Priority.choices)
    was_overridden = models.BooleanField(default=False)
    model_version = models.CharField(max_length=32, default="1.0.0")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"], name="idx_predlog_user_created"),
        ]

    def __str__(self) -> str:
        return f"{self.predicted_priority} -> {self.final_priority} ({self.confidence_score:.2f})"
