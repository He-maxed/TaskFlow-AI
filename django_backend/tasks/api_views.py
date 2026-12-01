"""DRF API views for tasks, Kanban updates, AI prediction, and analytics."""

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import PriorityPredictionLog, Task
from .serializers import TaskSerializer
from .services.analytics import get_user_analytics
from .services.ml_client import predict_task_priority
from .views import _apply_task_filters


class TaskViewSet(viewsets.ModelViewSet):
    """Authenticated, user-isolated REST API for TaskFlow AI tasks."""

    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Task.objects.filter(user=self.request.user).select_related("category")
        return _apply_task_filters(qs, self.request.query_params)

    def perform_create(self, serializer):
        with transaction.atomic():
            predicted = serializer.validated_data.get("ai_predicted_priority")
            confidence = serializer.validated_data.get("ai_confidence")
            priority = serializer.validated_data.get("priority", Task.Priority.MEDIUM)
            overridden = bool(predicted and predicted != priority)

            task = serializer.save(user=self.request.user, ai_overridden=overridden)
            if predicted and confidence is not None:
                PriorityPredictionLog.objects.create(
                    task=task,
                    user=self.request.user,
                    input_description=task.description or task.title,
                    predicted_priority=predicted,
                    confidence_score=float(confidence),
                    final_priority=task.priority,
                    was_overridden=overridden,
                )


class PredictPriorityAPIView(APIView):
    """Proxy priority prediction requests to the Flask ML microservice."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        description = request.data.get("description", "")
        if not isinstance(description, str) or not description.strip():
            return Response(
                {"error": "Description is required to predict priority."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = predict_task_priority(description)
        if not result.available:
            return Response(
                {
                    "available": False,
                    "error": result.error_message,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {
                "available": True,
                "predicted_priority": result.predicted_priority,
                "confidence": result.confidence,
                "probabilities": result.probabilities,
                "model_version": result.model_version,
            },
            status=status.HTTP_200_OK,
        )


class AnalyticsAPIView(APIView):
    """Return JSON analytics summary for the authenticated user."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(get_user_analytics(request.user), status=status.HTTP_200_OK)
