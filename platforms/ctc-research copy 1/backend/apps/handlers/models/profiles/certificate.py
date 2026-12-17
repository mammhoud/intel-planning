"""Reconstructed from migrations — original source missing from checkout."""

import django.db.models.deletion
import taggit.managers
import uuid
import wagtail.fields
from django.conf import settings
from django.db import models

class CertificateManager(models.Manager):
    """Manager helpers reconstructed from ``learning/site/certifications.py`` use."""

    def get_valid_certificates(self, user):
        """Valid certificates whose generic target is ``user``."""
        from django.contrib.contenttypes.models import ContentType

        user_ct = ContentType.objects.get_for_model(user.__class__)
        return self.filter(
            content_type=user_ct, object_id=user.pk, status='valid',
            is_verified=True,
        ).filter(models.Q(expiry_date__isnull=True) | models.Q(expiry_date__gte=timezone_localdate()))

    def get_expiring_soon(self, user, days: int = 30):
        """Valid certificates expiring within ``days`` days."""
        from datetime import timedelta

        from django.contrib.contenttypes.models import ContentType

        user_ct = ContentType.objects.get_for_model(user.__class__)
        horizon = timezone_localdate() + timedelta(days=days)
        return self.filter(
            content_type=user_ct, object_id=user.pk, status='valid',
            expiry_date__isnull=False, expiry_date__lte=horizon,
        )


def timezone_localdate():
    from django.utils import timezone

    return timezone.localdate()

class Certificate(models.Model):
    objects = CertificateManager()
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    issuer = models.CharField(max_length=200)
    certificate_id = models.CharField(blank=True, max_length=100, unique=True)
    certificate_url = models.URLField(blank=True)
    object_id = models.UUIDField(default=uuid.uuid4, editable=False)
    issue_date = models.DateField()
    expiry_date = models.DateField(blank=True, null=True)
    verified_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(choices=[('pending', 'Pending'), ('valid', 'Valid'), ('expired', 'Expired'), ('revoked', 'Revoked')], default='pending', max_length=10)
    verification_status = models.CharField(blank=True, max_length=50)
    certificate_file = models.FileField(blank=True, null=True, upload_to='certificates/')
    verification_file = models.FileField(blank=True, null=True, upload_to='certificates/verification/')
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    content_type = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='%(app_label)s_%(class)s_set', to='contenttypes.contenttype')
    verified_by = models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='%(app_label)s_%(class)s_verified_set', to=settings.AUTH_USER_MODEL)

    class Meta:
        verbose_name = 'Certificate'
        verbose_name_plural = 'Certificates'
        ordering = ['-issue_date']
        indexes = [models.Index(fields=['content_type', 'object_id'], name='handlers_ce_content_1392be_idx'), models.Index(fields=['status'], name='handlers_ce_status_a8df60_idx'), models.Index(fields=['issue_date'], name='handlers_ce_issue_d_a65645_idx'), models.Index(fields=['expiry_date'], name='handlers_ce_expiry__5ec269_idx')]
