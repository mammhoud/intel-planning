"""Reconstructed from migrations — original source missing from checkout."""

import django.db.models.deletion
import taggit.managers
import uuid
import wagtail.fields
from django.conf import settings
from django.db import models

class Message(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    object_id = models.UUIDField(default=uuid.uuid4, editable=False)
    sender_object_id = models.UUIDField()
    recipient_object_id = models.UUIDField()
    subject = models.CharField(max_length=200)
    content = models.TextField()
    summary = models.TextField(blank=True)
    message_type = models.CharField(choices=[('general', 'General'), ('system', 'System'), ('notification', 'Notification'), ('alert', 'Alert'), ('support', 'Support')], default='general', max_length=15)
    status = models.CharField(choices=[('draft', 'Draft'), ('sent', 'Sent'), ('delivered', 'Delivered'), ('read', 'Read'), ('failed', 'Failed')], default='draft', max_length=10)
    priority = models.PositiveSmallIntegerField(default=1)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True)
    has_attachments = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    recipient_content_type = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='%(app_label)s_received_messages', to='contenttypes.contenttype')
    replied_to = models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='replies', to='handlers.message')
    sender_content_type = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='%(app_label)s_sent_messages', to='contenttypes.contenttype')

    class Meta:
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['sender_content_type', 'sender_object_id'], name='handlers_me_sender__b86148_idx'), models.Index(fields=['recipient_content_type', 'recipient_object_id'], name='handlers_me_recipie_8f3662_idx'), models.Index(fields=['status'], name='handlers_me_status_f1921e_idx'), models.Index(fields=['is_read'], name='handlers_me_is_read_ecf921_idx'), models.Index(fields=['priority', 'created_at'], name='handlers_me_priorit_910ef2_idx')]
