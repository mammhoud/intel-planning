"""Reconstructed from migrations — original source missing from checkout."""

import django.db.models.deletion
import taggit.managers
import uuid
import wagtail.fields
from django.conf import settings
from django.db import models

class Note(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    title = models.CharField(max_length=200)
    content = models.TextField()
    summary = models.TextField(blank=True)
    object_id = models.UUIDField()
    visibility = models.CharField(choices=[('private', 'Private'), ('shared', 'Shared'), ('public', 'Public')], default='private', max_length=10)
    is_pinned = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    pinned_at = models.DateTimeField(blank=True, null=True)
    archived_at = models.DateTimeField(blank=True, null=True)
    content_type = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='%(app_label)s_%(class)s_set', to='contenttypes.contenttype')
    created_by = models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='%(app_label)s_created_notes', to=settings.AUTH_USER_MODEL)

    class Meta:
        verbose_name = 'Note'
        verbose_name_plural = 'Notes'
        ordering = ['-created_at']


class SharedNote(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    shared_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    note = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='shared_with', to='handlers.note')
    user = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='%(app_label)s_shared_notes', to=settings.AUTH_USER_MODEL)

    class Meta:
        verbose_name = 'Shared Note'
        verbose_name_plural = 'Shared Notes'
        ordering = ['-shared_at']
