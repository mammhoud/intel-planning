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
from modelcluster.models import ClusterableModel
from wagtail.admin.panels import FieldPanel
import wagtail.models
import django_fusion.routes.pages.mixins

class Module(ClusterableModel):
    sort_order = models.IntegerField(blank=True, editable=False, null=True)
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    order = models.PositiveIntegerField(default=0, verbose_name='Module Order')
    title = models.CharField(max_length=200, verbose_name='Module Title')
    description = models.TextField(blank=True, help_text='Brief description of this module', verbose_name='Description')
    is_preview = models.BooleanField(default=False, help_text='Make this module available for preview', verbose_name='Preview Module')
    is_extra = models.BooleanField(default=False, verbose_name='Is Extra Content')
    has_quiz = models.BooleanField(default=False, verbose_name='Has Quiz')
    has_assignment = models.BooleanField(default=False, verbose_name='Has Assignment')
    canonical_url = models.URLField(blank=True, help_text='Optional canonical URL for SEO', null=True, verbose_name='Canonical URL')
    course = modelcluster.fields.ParentalKey(on_delete=django.db.models.deletion.CASCADE, related_name='modules', to='lms.course', verbose_name='Parent Course')

    # Reconstructed admin panels (see course.py).
    panels = [
        FieldPanel('title'),
        FieldPanel('course'),
        FieldPanel('order'),
        FieldPanel('description'),
        FieldPanel('is_preview'),
        FieldPanel('is_extra'),
        FieldPanel('has_quiz'),
        FieldPanel('has_assignment'),
        FieldPanel('canonical_url'),
    ]

    class Meta:
        verbose_name = 'Module'
        verbose_name_plural = 'Modules'
        ordering = ['order']


class Specialization(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    title = models.CharField(max_length=200, verbose_name='Specialization Title')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, verbose_name='Description')
    is_active = models.BooleanField(default=True, verbose_name='Active')
    order = models.PositiveIntegerField(default=0, verbose_name='Display Order')
    icon = models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='specialization_icons', to='wagtailimages.image', verbose_name='Icon')

    class Meta:
        verbose_name = 'Specialization'
        verbose_name_plural = 'Specializations'
        ordering = ['order', 'title']


class CourseCategory(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    title = models.CharField(max_length=200, verbose_name='Category Title')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, verbose_name='Description')
    is_active = models.BooleanField(default=True, verbose_name='Active')
    order = models.PositiveIntegerField(default=0, verbose_name='Display Order')
    icon = models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='category_icons', to='wagtailimages.image', verbose_name='Icon')

    class Meta:
        verbose_name = 'Course Category'
        verbose_name_plural = 'Course Categories'
        ordering = ['order', 'title']
