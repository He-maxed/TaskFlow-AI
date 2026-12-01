"""URL routing for tasks HTML views and DRF APIs."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .api_views import AnalyticsAPIView, PredictPriorityAPIView, TaskViewSet
from .views import (
    analytics_view,
    category_delete_view,
    category_list_view,
    kanban_board_view,
    task_create_view,
    task_delete_view,
    task_detail_view,
    task_edit_view,
    task_list_view,
)

app_name = "tasks"

router = DefaultRouter()
router.register(r"tasks", TaskViewSet, basename="api-task")

urlpatterns = [
    path("", task_list_view, name="task_list"),
    path("tasks/create/", task_create_view, name="task_create"),
    path("tasks/<int:pk>/", task_detail_view, name="task_detail"),
    path("tasks/<int:pk>/edit/", task_edit_view, name="task_edit"),
    path("tasks/<int:pk>/delete/", task_delete_view, name="task_delete"),
    path("kanban/", kanban_board_view, name="kanban_board"),
    path("analytics/", analytics_view, name="analytics"),
    path("categories/", category_list_view, name="category_list"),
    path("categories/<int:pk>/delete/", category_delete_view, name="category_delete"),
    path("api/", include(router.urls)),
    path("api/predict-priority/", PredictPriorityAPIView.as_view(), name="api_predict_priority"),
    path("api/analytics/", AnalyticsAPIView.as_view(), name="api_analytics"),
]
