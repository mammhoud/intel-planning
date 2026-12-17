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
import wagtail.models
import django_fusion.routes.pages.mixins

class Lesson(ClusterableModel):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    sort_order = models.IntegerField(blank=True, editable=False, null=True)
    order = models.PositiveIntegerField(default=0, verbose_name='Lesson Order')
    title = models.CharField(max_length=200, verbose_name='Lesson Title')
    slug = models.SlugField(help_text='Unique identifier for URL structure.', unique=True, verbose_name='Slug')
    description = models.TextField(blank=True, help_text='Brief description of this lesson', verbose_name='Description')
    objectives = models.TextField(blank=True, help_text='Enter each objective on a new line', verbose_name='Learning Objectives')
    content = wagtail.fields.StreamField([('rich_text', 0), ('video', 1), ('image', 2), ('code', 3)], blank=True, block_lookup={0: ('wagtail.blocks.RichTextBlock', (), {'features': ['bold', 'italic', 'link', 'ol', 'ul'], 'label': 'Rich Text'}), 1: ('wagtail.embeds.blocks.EmbedBlock', (), {'template': 'blocks/media/video_lite.html'}), 2: ('wagtail.images.blocks.ImageChooserBlock', (), {'template': 'blocks/media/image_lite.html'}), 3: ('wagtail.blocks.TextBlock', (), {'help_text': 'Add code with syntax highlighting', 'label': 'Code Snippet'})}, verbose_name='Lesson Content')
    video_url = embed_video.fields.EmbedVideoField(blank=True, help_text='YouTube, Vimeo, or other embed video URL', verbose_name='Video URL')
    video_file = models.FileField(blank=True, null=True, upload_to='lesson_videos/', verbose_name='Video File')
    thumbnail = models.ImageField(blank=True, help_text='Preview image for the lesson', null=True, upload_to='lesson_thumbnails/', verbose_name='Thumbnail')
    duration = models.PositiveIntegerField(default=0, help_text='Lesson duration in minutes', verbose_name='Duration (minutes)')
    is_preview = models.BooleanField(default=False, help_text='Make this lesson available for free preview', verbose_name='Preview Lesson')
    is_active = models.BooleanField(default=True, verbose_name='Active')
    has_quiz = models.BooleanField(default=False, help_text='Check if this lesson contains an assessment', verbose_name='Includes Quiz')
    rating = models.DecimalField(decimal_places=2, default=0.0, max_digits=3, verbose_name='Average Rating')
    num_reviews = models.PositiveIntegerField(default=0, verbose_name='Review Count')
    additional_resources = models.FileField(blank=True, help_text='Supplementary materials for download', null=True, upload_to='lesson_resources/%Y/%m/%d/', verbose_name='Additional Resources')
    module = modelcluster.fields.ParentalKey(on_delete=django.db.models.deletion.CASCADE, related_name='lessons', to='lms.module', verbose_name='Parent Module')

    class Meta:
        verbose_name = 'Lesson'
        verbose_name_plural = 'Lessons'
        ordering = ['order']


class LessonResource(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    sort_order = models.IntegerField(blank=True, editable=False, null=True)
    title = models.CharField(max_length=200, verbose_name='Resource Title')
    description = models.TextField(blank=True, verbose_name='Description')
    file = models.FileField(upload_to='lesson_resources/', verbose_name='File')
    resource_type = models.CharField(choices=[('slides', 'Slides'), ('code', 'Code Files'), ('document', 'Document'), ('exercise', 'Exercise'), ('other', 'Other')], default='document', max_length=50, verbose_name='Resource Type')
    is_free = models.BooleanField(default=False, help_text='Available without enrollment', verbose_name='Free Resource')
    lesson = modelcluster.fields.ParentalKey(on_delete=django.db.models.deletion.CASCADE, related_name='resources', to='lms.lesson', verbose_name='Parent Lesson')

    class Meta:
        verbose_name = 'Lesson Resource'
        verbose_name_plural = 'Lesson Resources'
