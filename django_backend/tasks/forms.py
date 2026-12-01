"""Forms for creating and updating tasks and categories."""

from django import forms

from .models import Category, Task


class CategoryForm(forms.ModelForm):
    """Form for creating or editing a user task category."""

    class Meta:
        model = Category
        fields = ("name", "color")
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g., Engineering"}
            ),
            "color": forms.Select(attrs={"class": "form-select"}),
        }


class TaskForm(forms.ModelForm):
    """Form for creating or editing a task with optional AI prediction fields."""

    deadline = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(
            attrs={"class": "form-control", "type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"],
    )
    ai_predicted_priority = forms.CharField(required=False, widget=forms.HiddenInput())
    ai_confidence = forms.FloatField(required=False, widget=forms.HiddenInput())
    ai_model_version = forms.CharField(required=False, widget=forms.HiddenInput())

    class Meta:
        model = Task
        fields = ("title", "description", "category", "deadline", "status", "priority")
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Short, clear task title"}
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": (
                        "Describe task context, impact, and urgency for AI prediction..."
                    ),
                }
            ),
            "category": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "priority": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["category"].queryset = Category.objects.filter(user=user)
        else:
            self.fields["category"].queryset = Category.objects.none()
        self.fields["category"].empty_label = "No category"

    def clean_title(self) -> str:
        title = self.cleaned_data.get("title", "").strip()
        if not title:
            raise forms.ValidationError("Task title cannot be blank.")
        return title
