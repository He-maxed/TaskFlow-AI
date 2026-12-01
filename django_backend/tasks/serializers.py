"""DRF serializers for TaskFlow AI API endpoints."""

from rest_framework import serializers

from .models import Category, Task


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for user categories."""

    class Meta:
        model = Category
        fields = ("id", "name", "color")


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for Task CRUD and Kanban status updates."""

    category_name = serializers.CharField(source="category.name", read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "category",
            "category_name",
            "deadline",
            "status",
            "priority",
            "ai_predicted_priority",
            "ai_confidence",
            "ai_overridden",
            "is_overdue",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "ai_overridden", "is_overdue", "created_at", "updated_at")

    def validate_category(self, value):
        request = self.context.get("request")
        if value and request and value.user != request.user:
            raise serializers.ValidationError("Category does not belong to current user.")
        return value
