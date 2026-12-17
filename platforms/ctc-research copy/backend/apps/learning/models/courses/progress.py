"""Reconstructed from migrations — original source missing from checkout."""

import datetime
import django.core.validators
import django.db.models.deletion
import django_fusion.models.default
import django_fusion.models.model_cache
import django_fusion.core.context._context_mixins
import embed_video.fields
import modelcluster.fields
import modelsearch.index
import uuid
import wagtail.fields
from decimal import Decimal
from django.conf import settings
from django.db import models
import wagtail.models
import django_fusion.routes.pages.mixins

class LessonProgress(models.Model):
    class StatusChoices(models.TextChoices):
        NOT_STARTED = 'not_started', 'Not Started'
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        REVIEWED = 'reviewed', 'Reviewed'

    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)
    status = models.CharField(choices=StatusChoices.choices, default=StatusChoices.NOT_STARTED, max_length=20)
    progress = models.FloatField(default=0.0)
    time_spent = models.DurationField(default=datetime.timedelta)
    score = models.FloatField(blank=True, null=True)
    attempts = models.PositiveIntegerField(default=0)
    best_score = models.FloatField(blank=True, null=True)
    notes = models.TextField(blank=True)
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    last_accessed_at = models.DateTimeField(auto_now=True)
    lesson = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='progress', to='lms.lesson')
    user = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lesson_progress', to=settings.AUTH_USER_MODEL)

    class Meta:
        verbose_name = 'Lesson Progress'
        verbose_name_plural = 'Lesson Progress'
        ordering = ['-last_accessed_at']


class ModuleProgress(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)
    status = models.CharField(choices=[('not_started', 'Not Started'), ('in_progress', 'In Progress'), ('completed', 'Completed')], default='not_started', max_length=20)
    progress_percentage = models.FloatField(default=0.0)
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    last_accessed_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)
    time_spent_minutes = models.FloatField(default=0.0)
    enrollment = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='module_progress', to='lms.enrollment')
    module = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='progress', to='lms.module')

    class Meta:
        verbose_name = 'Module Progress'
        verbose_name_plural = 'Module Progress'
        ordering = ['module__order']
