"""Teacher-facing course forms."""

from __future__ import annotations

from django import forms

from plugins.learning.models import Course


class CourseDescriptionForm(forms.ModelForm):
    """The two public description fields a course instructor may edit."""

    class Meta:
        model = Course
        fields = ["short_description", "description"]
        widgets = {
            "short_description": forms.Textarea(attrs={"rows": 3}),
            "description": forms.Textarea(attrs={"rows": 10}),
        }
        labels = {
            "short_description": "Short description",
            "description": "Full description",
        }
        help_texts = {
            "short_description": "One or two sentences shown on the course card and hero.",
            "description": "The main course dossier description (HTML is allowed).",
        }