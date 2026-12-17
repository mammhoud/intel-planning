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

class CourseTag(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    name = models.CharField(db_index=True, help_text="Course tag name (e.g., 'Python', 'Web Development')", max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name = 'Course Tag'
        verbose_name_plural = 'Course Tags'
        ordering = ['name']
