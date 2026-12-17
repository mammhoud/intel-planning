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

class CoursesPage(django_fusion.routes.pages.mixins.WagtailPageMixin, wagtail.models.Page):
    page_ptr = models.OneToOneField(auto_created=True, on_delete=django.db.models.deletion.CASCADE, parent_link=True, primary_key=True, serialize=False, to='wagtailcore.page')
    show_page_at_footer = models.BooleanField(default=False, help_text='If enabled, this page will appear as a link in the footer menu.', verbose_name='Show Page at Footer')
    header_section = wagtail.fields.StreamField([('hero', 4)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'Subtitle', 'max_length': 255, 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'label': 'Title', 'max_length': 255, 'required': True}), 3: ('wagtail.blocks.RichTextBlock', (), {'label': 'Intro Text', 'required': False}), 4: ('wagtail.blocks.StructBlock', [[('background_image', 0), ('subtitle', 1), ('title', 2), ('intro_text', 3)]], {'icon': 'id-card', 'label': 'Header Section'})}, verbose_name='Header Section')
    cta_section = wagtail.fields.StreamField([('cta', 5)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'CTA Title', 'max_length': 200, 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'label': 'CTA Subtitle', 'max_length': 255, 'required': False}), 3: ('wagtail.blocks.CharBlock', (), {'label': 'Button Text', 'max_length': 50, 'required': False}), 4: ('wagtail.blocks.PageChooserBlock', (), {'label': 'Button Link', 'required': False}), 5: ('wagtail.blocks.StructBlock', [[('background_image', 0), ('title', 1), ('subtitle', 2), ('button_text', 3), ('button_link', 4)]], {'icon': 'bullhorn', 'label': 'Call To Action'})}, verbose_name='Call To Action')
    intro_text = wagtail.fields.RichTextField(blank=True, help_text='Short summary or introduction for this page.', verbose_name='Intro Text')
    items_per_page = models.PositiveIntegerField(default=9, help_text='Pagination setting for listed items.', verbose_name='Items per Page')
    head = wagtail.fields.StreamField([('page_title', 3)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'label': 'Page Title Background', 'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'Page Title', 'max_length': 200, 'required': True}), 2: ('wagtail.blocks.CharBlock', (), {'default': 'Home', 'label': 'Breadcrumb Home Text', 'max_length': 50}), 3: ('wagtail.blocks.StructBlock', [[('page_title_background', 0), ('page_title', 1), ('breadcrumb_home_text', 2)]], {'icon': 'image', 'label': 'Page Title Section'})}, max_length=1, null=True, verbose_name='Header Section')
    introduction = wagtail.fields.RichTextField(blank=True, help_text='Text describing the page or highlighting available courses.', verbose_name='Introduction')
    selected_courses = modelcluster.fields.ParentalManyToManyField(blank=True, help_text='Select which courses to display on this page. Only published courses will be shown.', related_name='displayed_in_index', to='lms.course')

    class Meta:
        verbose_name = 'Courses Page'
        verbose_name_plural = 'Courses Pages'
