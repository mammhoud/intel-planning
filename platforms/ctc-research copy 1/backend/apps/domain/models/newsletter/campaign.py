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

class Campaign(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    name = models.CharField(help_text='Internal name for this campaign', max_length=255, verbose_name='Campaign Name')
    subject = models.CharField(max_length=255, verbose_name='Email Subject')
    preview_text = models.CharField(blank=True, default='', help_text='Text shown in email client preview', max_length=150, verbose_name='Preview Text')
    content = wagtail.fields.RichTextField(help_text='Main content of the newsletter', verbose_name='Content')
    status = models.CharField(choices=[('draft', 'Draft'), ('scheduled', 'Scheduled'), ('sending', 'Sending'), ('sent', 'Sent'), ('cancelled', 'Cancelled')], db_index=True, default='draft', max_length=20, verbose_name='Status')
    scheduled_at = models.DateTimeField(blank=True, null=True, verbose_name='Scheduled At')
    sent_at = models.DateTimeField(blank=True, null=True, verbose_name='Sent At')
    total_sent = models.PositiveIntegerField(default=0, verbose_name='Total Sent')
    total_opened = models.PositiveIntegerField(default=0, verbose_name='Total Opened')
    total_clicked = models.PositiveIntegerField(default=0, verbose_name='Total Clicked')
    total_bounced = models.PositiveIntegerField(default=0, verbose_name='Total Bounced')
    total_unsubscribed = models.PositiveIntegerField(default=0, verbose_name='Total Unsubscribed')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = 'Campaign'
        verbose_name_plural = 'Campaigns'
        db_table = 'newsletter_campaign'
        ordering = ['-created_at']

    def get_open_rate(self) -> float:
        """Open rate as a percentage of delivered messages."""
        if not self.total_sent:
            return 0.0
        return round((self.total_opened or 0) * 100.0 / self.total_sent, 2)

    def schedule(self, when=None):
        """Queue the campaign for delivery at ``when`` (defaults to now)."""
        from django.utils import timezone

        self.scheduled_at = when or timezone.now()
        self.status = 'scheduled'
        self.save(update_fields=['scheduled_at', 'status', 'updated_at'])
        return self
