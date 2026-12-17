"""Reconstructed from migrations — original source missing from checkout."""

import django.db.models.deletion
import taggit.managers
import uuid
import wagtail.fields
from django.conf import settings
from django.db import models


class PrivacyPolicy(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    title = models.CharField(default='Privacy Policy', max_length=255, verbose_name='title')
    version = models.CharField(max_length=50, unique=True, verbose_name='version')
    content = models.TextField(verbose_name='content')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='created at')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='updated at')
    is_active = models.BooleanField(default=True, verbose_name='active')

    class Meta:
        verbose_name = 'Privacy Policy'
        verbose_name_plural = 'Privacy Policies'
        ordering = ['-created_at']


class PrivacyConsent(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    consented_at = models.DateTimeField(auto_now_add=True, verbose_name='consented at')
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name='IP address')
    user_agent = models.TextField(blank=True, verbose_name='user agent')
    is_active = models.BooleanField(default=True, verbose_name='active')
    user = models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='%(app_label)s_privacy_consent', to=settings.AUTH_USER_MODEL, verbose_name='user')
    policy = models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='consents', to='handlers.privacypolicy', verbose_name='policy')

    class Meta:
        verbose_name = 'Privacy Consent'
        verbose_name_plural = 'Privacy Consents'
        ordering = ['-consented_at']

    @classmethod
    def has_consented(cls, user, policy=None):
        """Check if user has consented to the privacy policy."""
        if not user.is_authenticated:
            return False

        if policy is None:
            policy = PrivacyPolicy.objects.filter(is_active=True).first()

        if not policy:
            return False

        return cls.objects.filter(
            user=user, policy=policy, is_active=True
        ).exists()

    @classmethod
    def record_consent(cls, user, policy=None, ip_address=None, user_agent=None):
        """Record user consent to privacy policy."""
        if policy is None:
            policy = PrivacyPolicy.objects.filter(is_active=True).first()

        if not policy:
            raise ValueError("No active privacy policy found")

        consent, created = cls.objects.update_or_create(
            user=user,
            policy=policy,
            defaults={
                "ip_address": ip_address,
                "user_agent": user_agent,
                "is_active": True,
                "consented_at": timezone.now(),
            },
        )

        return consent, created


class TermsOfService(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    title = models.CharField(default='Terms of Service', max_length=255, verbose_name='title')
    version = models.CharField(max_length=50, unique=True, verbose_name='version')
    content = models.TextField(verbose_name='content')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='created at')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='updated at')
    is_active = models.BooleanField(default=True, verbose_name='active')

    class Meta:
        verbose_name = 'Terms of Service'
        verbose_name_plural = 'Terms of Service'
        ordering = ['-created_at']


class TermsConsent(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    consented_at = models.DateTimeField(auto_now_add=True, verbose_name='consented at')
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name='IP address')
    user_agent = models.TextField(blank=True, verbose_name='user agent')
    is_active = models.BooleanField(default=True, verbose_name='active')
    user = models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='%(app_label)s_terms_consent', to=settings.AUTH_USER_MODEL, verbose_name='user')
    terms = models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='consents', to='handlers.termsofservice', verbose_name='terms')

    class Meta:
        verbose_name = 'Terms Consent'
        verbose_name_plural = 'Terms Consents'
        ordering = ['-consented_at']

    @classmethod
    def has_consented(cls, user, terms=None):
        """Check if user has consented to the terms of service."""
        if not user.is_authenticated:
            return False

        if terms is None:
            terms = TermsOfService.objects.filter(is_active=True).first()

        if not terms:
            return False

        return cls.objects.filter(
            user=user, terms=terms, is_active=True
        ).exists()

    @classmethod
    def record_consent(cls, user, terms=None, ip_address=None, user_agent=None):
        """Record user consent to terms of service."""
        if terms is None:
            terms = TermsOfService.objects.filter(is_active=True).first()

        if not terms:
            raise ValueError("No active terms of service found")

        consent, created = cls.objects.update_or_create(
            user=user,
            terms=terms,
            defaults={
                "ip_address": ip_address,
                "user_agent": user_agent,
                "is_active": True,
                "consented_at": timezone.now(),
            },
        )

        return consent, created