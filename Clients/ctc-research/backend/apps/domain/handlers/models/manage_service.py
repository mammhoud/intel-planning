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

class Service(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    name = models.CharField(max_length=200, verbose_name='Service Name')
    overview = models.CharField(blank=True, help_text='A short tagline or one-sentence summary for the service.', max_length=300, verbose_name='Overview')
    description = models.TextField(blank=True, help_text='Detailed description of the service and its purpose.', verbose_name='Description')
    category = models.CharField(choices=[('lms', 'Learning Management System (LMS)'), ('crm', 'Customer Relationship Management (CRM)'), ('therapy', 'Therapy & Counselling'), ('consulting', 'Consulting Services'), ('support', 'Customer Support'), ('other', 'Other')], default='other', max_length=50, verbose_name='Category')
    icon = models.CharField(blank=True, help_text="Optional icon class (e.g., 'fa-solid fa-laptop').", max_length=100, verbose_name='Icon')
    price = models.DecimalField(blank=True, decimal_places=2, help_text='Base price for this service.', max_digits=10, null=True, verbose_name='Base Price')
    pricing_notes = models.TextField(blank=True, help_text='Optional notes about pricing or subscription tiers.', verbose_name='Pricing Details')
    title = models.CharField(blank=True, help_text='Optional title for the content section.', max_length=200, verbose_name='Section Title')
    content = wagtail.fields.StreamField([('rich_text', 0), ('services_section', 3)], blank=True, block_lookup={0: ('wagtail.blocks.RichTextBlock', (), {}), 1: ('wagtail.blocks.CharBlock', (), {'max_length': 100, 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'max_length': 200, 'required': True}), 3: ('wagtail.blocks.StructBlock', [[('subtitle', 1), ('title', 2)]], {})}, help_text='Dynamic content sections for the service.', verbose_name='Content')
    is_visible = models.BooleanField(default=True, help_text='Controls whether this section appears on the frontend.', verbose_name='Is Visible')
    is_active = models.BooleanField(default=True, help_text='Determines whether this service is currently available.', verbose_name='Is Active')
    image = models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='wagtailimages.image', verbose_name='Image')

    class Meta:
        verbose_name = 'Service'
        verbose_name_plural = 'Services'
        db_table = 'services'
        ordering = ['name']
