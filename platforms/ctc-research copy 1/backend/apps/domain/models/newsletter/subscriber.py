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


def _new_token() -> str:
    """Random 64-char token for confirmation/unsubscribe links."""
    import secrets

    return secrets.token_hex(32)


class Subscriber(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    email = models.EmailField(db_index=True, max_length=254, unique=True, verbose_name='Email Address')
    name = models.CharField(blank=True, default='', max_length=100, verbose_name='Name')
    status = models.CharField(choices=[('pending', 'Pending Confirmation'), ('confirmed', 'Confirmed'), ('unsubscribed', 'Unsubscribed'), ('bounced', 'Bounced')], db_index=True, default='pending', max_length=20, verbose_name='Status')
    confirmation_token = models.CharField(blank=True, default=_new_token, max_length=64, verbose_name='Confirmation Token')
    unsubscribe_token = models.CharField(blank=True, default=_new_token, max_length=64, verbose_name='Unsubscribe Token')
    confirmed_at = models.DateTimeField(blank=True, null=True, verbose_name='Confirmed At')
    unsubscribed_at = models.DateTimeField(blank=True, null=True, verbose_name='Unsubscribed At')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    source = models.CharField(blank=True, default='', help_text='Where the subscriber signed up from', max_length=100, verbose_name='Source')

    class Meta:
        verbose_name = 'Subscriber'
        verbose_name_plural = 'Subscribers'
        db_table = 'newsletter_subscriber'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['status', 'created_at'], name='newsletter__status_fb4876_idx'), models.Index(fields=['confirmation_token'], name='newsletter__confirm_cde183_idx'), models.Index(fields=['unsubscribe_token'], name='newsletter__unsubsc_cc7505_idx')]

    @property
    def is_active(self) -> bool:
        """Only confirmed subscribers are active recipients."""
        return self.status == 'confirmed'

    def confirm(self) -> bool:
        """Mark the subscription as confirmed (reconstructed helper)."""
        self.status = 'confirmed'
        self.confirmed_at = django.utils.timezone.now()
        self.save(update_fields=['status', 'confirmed_at', 'updated_at'])
        return True

    def unsubscribe(self) -> bool:
        """Mark the subscription as unsubscribed (reconstructed helper)."""
        self.status = 'unsubscribed'
        self.unsubscribed_at = django.utils.timezone.now()
        self.save(update_fields=['status', 'unsubscribed_at', 'updated_at'])
        return True
