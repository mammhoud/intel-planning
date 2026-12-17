"""Reconstructed from migrations — original source missing from checkout."""

import colorfield.fields
import django.db.models.deletion
import django_fusion.core.context._context_mixins
import uuid
import wagtail.fields
from django.conf import settings
from django.db import models
import wagtail.models
import django_fusion.routes.pages.mixins
import modelcluster.fields
import apps.content.models.products
import django.utils.timezone
import modelsearch.index
from decimal import Decimal

class ServicesPage(django_fusion.routes.pages.mixins.WagtailPageMixin, wagtail.models.Page):
    template = "base_page.html"
    template_name = "services/main.html"
    fragment_name = "services.index"
    page_ptr = models.OneToOneField(auto_created=True, on_delete=django.db.models.deletion.CASCADE, parent_link=True, primary_key=True, serialize=False, to='wagtailcore.page')
    show_page_at_footer = models.BooleanField(default=False, help_text='If enabled, this page will appear as a link in the footer menu.', verbose_name='Show Page at Footer')
    header_section = wagtail.fields.StreamField([('hero', 4)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'Subtitle', 'max_length': 255, 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'label': 'Title', 'max_length': 255, 'required': True}), 3: ('wagtail.blocks.RichTextBlock', (), {'label': 'Intro Text', 'required': False}), 4: ('wagtail.blocks.StructBlock', [[('background_image', 0), ('subtitle', 1), ('title', 2), ('intro_text', 3)]], {'icon': 'id-card', 'label': 'Header Section'})}, verbose_name='Header Section')
    cta_section = wagtail.fields.StreamField([('cta', 5)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'CTA Title', 'max_length': 200, 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'label': 'CTA Subtitle', 'max_length': 255, 'required': False}), 3: ('wagtail.blocks.CharBlock', (), {'label': 'Button Text', 'max_length': 50, 'required': False}), 4: ('wagtail.blocks.PageChooserBlock', (), {'label': 'Button Link', 'required': False}), 5: ('wagtail.blocks.StructBlock', [[('background_image', 0), ('title', 1), ('subtitle', 2), ('button_text', 3), ('button_link', 4)]], {'icon': 'bullhorn', 'label': 'Call To Action'})}, verbose_name='Call To Action')
    intro_text = wagtail.fields.RichTextField(blank=True, help_text='Short summary or introduction for this page.', verbose_name='Intro Text')
    items_per_page = models.PositiveIntegerField(default=9, help_text='Pagination setting for listed items.', verbose_name='Items per Page')

    class Meta:
        verbose_name = 'Services Page'
        verbose_name_plural = 'Services Pages'
        db_table = 'content_servicespage'
