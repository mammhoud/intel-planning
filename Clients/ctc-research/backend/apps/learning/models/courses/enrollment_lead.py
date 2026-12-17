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

class CourseEnrollmentLead(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        ENROLLED = 'enrolled', 'Enrolled'
        CANCELLED = 'cancelled', 'Cancelled'

    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    email = models.EmailField(db_index=True, max_length=254)
    full_name = models.CharField(max_length=255)
    phone = models.CharField(blank=True, help_text='Phone number for contact', max_length=20)
    status = models.CharField(choices=Status.choices, db_index=True, default=Status.PENDING, max_length=20)
    notes = models.TextField(blank=True, help_text='Internal notes about this lead')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    enrolled_at = models.DateTimeField(blank=True, help_text='When the user actually enrolled', null=True)
    course = models.ForeignKey(help_text='Course being enrolled', on_delete=django.db.models.deletion.CASCADE, related_name='enrollment_leads', to='lms.course')

    class Meta:
        verbose_name = 'Course Enrollment Lead'
        verbose_name_plural = 'Course Enrollment Leads'
        ordering = ['-created_at']
