"""Admin registrations for tasks app."""

from django.contrib import admin

from .models import Category, PriorityPredictionLog, Task

admin.site.register(Category)
admin.site.register(Task)
admin.site.register(PriorityPredictionLog)
