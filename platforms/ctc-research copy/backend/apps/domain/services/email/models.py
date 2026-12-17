"""Reconstructed from migrations — original source missing from checkout."""

import apps.domain.models.coupon
import colorfield.fields
import django.core.validators
import django.db.models.deletion
import django.utils.timezone
import modelcluster.fields
import modelsearch.index
import taggit.managers
import uuid
import wagtail.fields
import wagtail.models.preview
from django.conf import settings
from django.db import models
from django.db.migrations.exceptions import IrreversibleError

class EmailLog(models.Model):
    class Status(models.TextChoices):
        QUEUED = 'queued', 'Queued'
        SENDING = 'sending', 'Sending'
        SENT = 'sent', 'Sent'
        FAILED = 'failed', 'Failed'
        BOUNCED = 'bounced', 'Bounced'

    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    recipient = models.EmailField(db_index=True, max_length=254)
    subject = models.CharField(max_length=255)
    status = models.CharField(choices=[('queued', 'Queued'), ('sending', 'Sending'), ('sent', 'Sent'), ('failed', 'Failed'), ('bounced', 'Bounced')], db_index=True, default='queued', max_length=20)
    template_used = models.CharField(blank=True, max_length=255)
    message_body = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    retry_count = models.PositiveIntegerField(default=0)
    last_retry_at = models.DateTimeField(blank=True, null=True)
    group_name = models.CharField(blank=True, max_length=100)
    task_id = models.CharField(blank=True, db_index=True, max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    invitation_token = models.CharField(blank=True, db_index=True, default=None, help_text='Secure token for invitation links', max_length=255, null=True, unique=True)
    token_expires_at = models.DateTimeField(blank=True, db_index=True, help_text='Token expiration time (default: 7 days)', null=True)
    user = models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='email_logs', to=settings.AUTH_USER_MODEL)

    class Meta:
        db_table = 'ca_email_log'
        ordering = ['-timestamp']
        indexes = [models.Index(fields=['status', 'timestamp'], name='ca_email_lo_status_51ec47_idx'), models.Index(fields=['recipient', 'timestamp'], name='ca_email_lo_recipie_6b4f0a_idx'), models.Index(fields=['task_id'], name='ca_email_lo_task_id_671b67_idx'), models.Index(fields=['recipient', 'status', 'timestamp'], name='ca_email_lo_recipie_f07132_idx')]

    def mark_sent(self):
        """Mark this entry as delivered and stamp ``sent_at``.

        Called by ``EmailService._send_now`` after the provider accepts the
        message; without it a successful send stayed ``sending`` forever.
        """
        self.status = self.Status.SENT
        self.sent_at = django.utils.timezone.now()
        self.error_message = ''
        self.save(update_fields=['status', 'sent_at', 'error_message', 'updated_at'])

    def mark_failed(self, error_message=''):
        """Mark this entry as failed with the provider's message."""
        self.status = self.Status.FAILED
        self.error_message = str(error_message or '')[:2000]
        self.retry_count = (self.retry_count or 0) + 1
        self.last_retry_at = django.utils.timezone.now()
        self.save(
            update_fields=[
                'status',
                'error_message',
                'retry_count',
                'last_retry_at',
                'updated_at',
            ]
        )
