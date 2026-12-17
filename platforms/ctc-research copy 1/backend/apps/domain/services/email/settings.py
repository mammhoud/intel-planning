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

class EmailSettings(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    default_from_email = models.EmailField(default='noreply@example.com', max_length=254, verbose_name='Default From Email')
    default_from_name = models.CharField(default='Operit Custom Platform Research', max_length=100, verbose_name='Default From Name')
    enable_tracking = models.BooleanField(default=True, help_text='Track email opens and clicks in newsletters.', verbose_name='Enable Tracking')
    use_marketing_consent = models.BooleanField(default=True, help_text='Only send newsletters to users who opted in.', verbose_name='Require Marketing Consent')
    max_daily_emails = models.PositiveIntegerField(default=1000, help_text='Maximum number of emails that can be sent per day.', verbose_name='Max Daily Emails')
    batch_size = models.PositiveIntegerField(default=100, help_text='Emails per sending batch.', verbose_name='Batch Size')
    smtp_server = models.CharField(blank=True, help_text='Optional custom SMTP host for sending.', max_length=255, verbose_name='SMTP Server')
    analytics_provider = models.CharField(blank=True, help_text='Optional service for email analytics (e.g., Mailchimp, Sendgrid).', max_length=255, verbose_name='Analytics Provider')
    language = models.CharField(choices=[('en', 'English'), ('fr', 'French'), ('de', 'German'), ('es', 'Spanish'), ('ar', 'العربيّة')], default='en', help_text="Language code for these settings (e.g., 'en', 'fr').", max_length=10, verbose_name='Language Code')
    active = models.BooleanField(default=False, help_text='Designates whether these settings are active for this language. Only one active per language.', verbose_name='Active')

    class Meta:
        verbose_name = 'Email Settings'
        verbose_name_plural = 'Email Settings'
        constraints = [models.UniqueConstraint(condition=models.Q(('active', True)), fields=('language',), name='unique_active_email_settings_per_language')]
