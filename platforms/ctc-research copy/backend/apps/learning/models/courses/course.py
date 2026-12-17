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

from apps.learning.models.courses.caching import CourseCachingMixin


class Course(CourseCachingMixin, modelsearch.index.Indexed, django_fusion.models.model_cache.ModelCacheMixin, ClusterableModel):
    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    title = models.CharField(max_length=200, unique=True, verbose_name='Course Title')
    slug = models.SlugField(help_text='URL-friendly identifier for this course.', max_length=255, unique=True, verbose_name='Slug')
    preview_video = wagtail.fields.StreamField([('preview_video', 0)], blank=True, block_lookup={0: ('wagtail.embeds.blocks.EmbedBlock', (), {'template': 'blocks/media/video_lite.html'})}, help_text='An embedded preview or introduction video.', null=True, verbose_name='Preview Video')
    overview = wagtail.fields.StreamField([('heading', 0), ('paragraph', 1), ('image', 2), ('quote', 11), ('embed', 12), ('table', 29), ('typed_table', 50), ('info_section', 58)], blank=True, block_lookup={0: ('wagtail.blocks.CharBlock', (), {'help_text': 'Main heading for this section.', 'icon': 'title', 'label': 'Heading'}), 1: ('wagtail.blocks.RichTextBlock', (), {'features': ['h2', 'h3', 'bold', 'italic', 'link', 'ol', 'ul', 'code'], 'icon': 'pilcrow', 'label': 'Paragraph'}), 2: ('wagtail.images.blocks.ImageChooserBlock', (), {'help_text': 'Optional image for this section.', 'icon': 'image', 'label': 'Image'}), 3: ('wagtail.blocks.TextBlock', (), {'help_text': 'The quoted text.', 'label': 'Quote Text', 'required': True}), 4: ('wagtail.blocks.CharBlock', (), {'help_text': "Who said it (e.g., 'John Doe, CEO of Company').", 'label': 'Citation', 'max_length': 200, 'required': False}), 5: ('wagtail.blocks.URLBlock', (), {'help_text': 'Optional link for the citation.', 'label': 'Citation URL', 'required': False}), 6: ('wagtail.images.blocks.ImageChooserBlock', (), {'help_text': 'Optional photo of the person quoted.', 'label': 'Avatar Image', 'required': False}), 7: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('default', 'Default'), ('large', 'Large Text'), ('border', 'With Border'), ('icon', 'With Quote Icon'), ('highlight', 'Highlighted Background')], 'label': 'Quote Style', 'required': False}), 8: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('left', 'Left Aligned'), ('center', 'Center Aligned'), ('right', 'Right Aligned')], 'label': 'Alignment', 'required': False}), 9: ('wagtail.blocks.BooleanBlock', (), {'default': True, 'label': 'Show Quote Icon', 'required': False}), 10: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('top-left', 'Top Left'), ('top', 'Top Center'), ('left', 'Left Side')], 'label': 'Icon Position', 'required': False}), 11: ('wagtail.blocks.StructBlock', [[('quote_text', 3), ('citation', 4), ('citation_url', 5), ('avatar', 6), ('quote_style', 7), ('alignment', 8), ('quote_icon', 9), ('icon_position', 10)]], {'template': 'blocks/content/block_quote.html'}), 12: ('wagtail.embeds.blocks.EmbedBlock', (), {'help_text': 'Embed a video or external media (YouTube, Vimeo, etc.)', 'icon': 'media', 'label': 'Embedded Video/Media'}), 13: ('wagtail.contrib.table_block.blocks.TableBlock', (), {'help_text': 'Enter table data with rows and columns.', 'label': 'Table Data', 'required': True, 'template': 'blocks/partials/enhanced_table.html'}), 14: ('wagtail.blocks.CharBlock', (), {'help_text': 'Optional caption displayed above or below the table.', 'label': 'Table Caption', 'max_length': 200, 'required': False}), 15: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('top', 'Top'), ('bottom', 'Bottom')], 'label': 'Caption Position', 'required': False}), 16: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('default', 'Default'), ('striped', 'Striped Rows'), ('bordered', 'Bordered'), ('hover', 'Hover Effects'), ('condensed', 'Condensed'), ('responsive', 'Responsive Scroll')], 'label': 'Table Style', 'required': False}), 17: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('default', 'Default Header'), ('dark', 'Dark Header'), ('light', 'Light Header'), ('primary', 'Primary Color'), ('secondary', 'Secondary Color')], 'label': 'Header Style', 'required': False}), 18: ('wagtail.blocks.BooleanBlock', (), {'default': True, 'help_text': 'Alternate row background colors for better readability.', 'label': 'Zebra Striping', 'required': False}), 19: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Allow sorting by clicking column headers.', 'label': 'Sortable Columns', 'required': False}), 20: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Add search/filter functionality.', 'label': 'Searchable', 'required': False}), 21: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Split large tables into pages.', 'label': 'Pagination', 'required': False}), 22: ('wagtail.blocks.IntegerBlock', (), {'default': 10, 'label': 'Rows Per Page', 'max_value': 100, 'min_value': 5, 'required': False}), 23: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Allow exporting table data to CSV/Excel.', 'label': 'Exportable', 'required': False}), 24: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('csv', 'CSV'), ('excel', 'Excel'), ('pdf', 'PDF'), ('print', 'Print')]}), 25: ('wagtail.blocks.ListBlock', (24,), {'default': ['csv'], 'label': 'Export Formats', 'required': False}), 26: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Keep header visible while scrolling.', 'label': 'Fixed Header', 'required': False}), 27: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Allow users to resize columns.', 'label': 'Column Resizing', 'required': False}), 28: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Allow selecting rows (checkboxes).', 'label': 'Row Selection', 'required': False}), 29: ('wagtail.blocks.StructBlock', [[('table', 13), ('caption', 14), ('caption_position', 15), ('table_style', 16), ('header_style', 17), ('zebra_striping', 18), ('sortable', 19), ('searchable', 20), ('pagination', 21), ('rows_per_page', 22), ('exportable', 23), ('export_formats', 25), ('fixed_header', 26), ('column_resizing', 27), ('row_selection', 28)]], {'label': 'Table', 'template': 'blocks/partials/enhanced_table.html'}), 30: ('wagtail.blocks.CharBlock', (), {'label': 'Table Title', 'max_length': 200, 'required': False}), 31: ('wagtail.blocks.RichTextBlock', (), {'label': 'Table Description', 'required': False}), 32: ('wagtail.blocks.CharBlock', (), {'label': 'Column Name', 'required': True}), 33: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'label': 'Required'}), 34: ('wagtail.blocks.IntegerBlock', (), {'label': 'Max Length', 'required': False}), 35: ('wagtail.blocks.StructBlock', [[('name', 32), ('required', 33), ('max_length', 34)]], {'label': 'Text Column'}), 36: ('wagtail.blocks.IntegerBlock', (), {'label': 'Minimum Value', 'required': False}), 37: ('wagtail.blocks.IntegerBlock', (), {'label': 'Maximum Value', 'required': False}), 38: ('wagtail.blocks.StructBlock', [[('name', 32), ('required', 33), ('min_value', 36), ('max_value', 37)]], {'label': 'Number Column'}), 39: ('wagtail.blocks.CharBlock', (), {'default': 'YYYY-MM-DD', 'label': 'Date Format'}), 40: ('wagtail.blocks.StructBlock', [[('name', 32), ('required', 33), ('format', 39)]], {'label': 'Date Column'}), 41: ('wagtail.blocks.CharBlock', (), {'label': 'Option'}), 42: ('wagtail.blocks.ListBlock', (41,), {'label': 'Choices'}), 43: ('wagtail.blocks.StructBlock', [[('name', 32), ('required', 33), ('choices', 42)]], {'label': 'Choice Column'}), 44: ('wagtail.blocks.StreamBlock', [[('text_column', 35), ('number_column', 38), ('date_column', 40), ('choice_column', 43)]], {'label': 'Column Definitions', 'max_num': 10}), 45: ('wagtail.contrib.typed_table_block.blocks.TypedTableBlock', [[]], {'help_text': 'Table data will be dynamically generated based on column definitions.', 'label': 'Table Data', 'template': 'blocks/partials/enhanced_table.html'}), 46: ('wagtail.blocks.CharBlock', (), {'label': 'Text'}), 47: ('wagtail.blocks.FloatBlock', (), {'label': 'Number'}), 48: ('wagtail.blocks.RichTextBlock', (), {'label': 'Rich Text'}), 49: ('wagtail.blocks.CharBlock', (), {'label': 'File Link'}), 50: ('wagtail.blocks.StructBlock', [[('table_title', 30), ('table_description', 31), ('column_definitions', 44), ('table_data', 45), ('text', 46), ('number', 47), ('rich_text', 48), ('file', 49)]], {'label': 'Typed Table'}), 51: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('overview', 'Overview'), ('details', 'Details'), ('requirements', 'Requirements'), ('resources', 'Resources')], 'help_text': 'Defines what kind of section this is.', 'label': 'Section Type', 'required': False}), 52: ('wagtail.blocks.CharBlock', (), {'help_text': 'Optional heading for the section.', 'label': 'Heading', 'required': False}), 53: ('wagtail.blocks.RichTextBlock', (), {'features': ['h2', 'h3', 'bold', 'italic', 'link', 'ol', 'ul', 'code'], 'help_text': 'Main descriptive text for this section.', 'label': 'Body Text', 'required': False}), 54: ('wagtail.images.blocks.ImageChooserBlock', (), {'help_text': 'Optional image for this section.', 'label': 'Image', 'required': False}), 55: ('wagtail.embeds.blocks.EmbedBlock', (), {'help_text': 'Insert a YouTube/Vimeo or other embed URL.', 'label': 'Embedded Media', 'required': False}), 56: ('wagtail.blocks.CharBlock', (), {'label': 'List Item'}), 57: ('wagtail.blocks.ListBlock', (56,), {'label': 'Key Points', 'required': False}), 58: ('wagtail.blocks.StructBlock', [[('section_type', 51), ('heading', 52), ('body', 53), ('image', 54), ('embed', 55), ('list_items', 57)]], {})}, help_text='Main course description content.', verbose_name='Course Overview')
    short_description = models.TextField(blank=True, help_text='Brief description for course cards and previews.', verbose_name='Short Description')
    description = wagtail.fields.RichTextField(blank=True, help_text='Detailed course description.', verbose_name='Full Description')
    objectives = models.TextField(blank=True, help_text='What students will learn (one per line)', verbose_name='Learning Objectives')
    requirements = models.TextField(blank=True, help_text='Prerequisites and requirements (one per line)', verbose_name='Requirements')
    target_audience = models.TextField(blank=True, help_text='Who this course is for (one per line)', verbose_name='Target Audience')
    price = models.DecimalField(decimal_places=2, default=0.0, max_digits=10, verbose_name='Base Price')
    original_price = models.DecimalField(blank=True, decimal_places=2, default=0.0, help_text='Price before discount for showing strikethrough', max_digits=10, verbose_name='Original Price')
    discount_percentage = models.DecimalField(decimal_places=2, default=0.0, max_digits=5, verbose_name='Discount Percentage')
    discount_until = models.DateField(blank=True, null=True, verbose_name='Discount Valid Until')
    tax_percentage = models.DecimalField(decimal_places=2, default=0.0, help_text='Tax percentage applied after discount (e.g. 15 for 15%).', max_digits=5, verbose_name='Tax %')
    final_price = models.DecimalField(decimal_places=2, default=0.0, editable=False, help_text='Auto-calculated: (price - discount) + tax. Do not edit.', max_digits=10, verbose_name='Final Price')
    coupon = models.CharField(blank=True, help_text='Optional coupon code attached to this course.', max_length=100, null=True, verbose_name='Coupon')
    enrolled_count = models.PositiveIntegerField(default=0, verbose_name='Enrolled Students')
    is_published = models.BooleanField(default=False, verbose_name='Published Status')
    is_featured = models.BooleanField(default=False, verbose_name='Featured Course')
    is_active = models.BooleanField(default=True, verbose_name='Active')
    publication_date = models.DateTimeField(blank=True, null=True, verbose_name='Publication Date')
    canonical_url = models.URLField(blank=True, help_text='Optional canonical URL for SEO', null=True, verbose_name='Canonical URL')
    language = models.CharField(choices=[('en', 'English'), ('ar', 'Arabic'), ('es', 'Spanish'), ('fr', 'French')], default='en', max_length=100, verbose_name='Course Language')
    difficulty_level = models.CharField(choices=[('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced')], default='beginner', max_length=20, verbose_name='Difficulty Level')
    duration = models.PositiveIntegerField(default=0, help_text='Total course duration in hours', verbose_name='Total Duration (hours)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Last Updated')
    pass_percentage = models.DecimalField(decimal_places=2, default=70.0, help_text='Percentage required to pass the course.', max_digits=5, verbose_name='Passing Percentage')
    has_certificate = models.BooleanField(default=False, help_text='Indicates if the course offers a certificate upon completion.', verbose_name='Certificate Available')
    header_image = models.ForeignKey(blank=True, help_text='Large header image for course detail page', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='course_header_images', to='wagtailimages.image', verbose_name='Header Image')
    image = models.ForeignKey(blank=True, help_text='Main course image/thumbnail', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='course_images', to='wagtailimages.image', verbose_name='Course Image')
    instructor = models.ForeignKey(limit_choices_to={'groups__name': 'Instructors'}, on_delete=django.db.models.deletion.CASCADE, related_name='courses_taught', to=settings.AUTH_USER_MODEL, verbose_name='Instructor')
    categories = models.ManyToManyField(blank=True, related_name='courses', to='lms.coursecategory', verbose_name='Categories')
    tags = models.ManyToManyField(blank=True, related_name='courses', to='lms.coursetag', verbose_name='Tags')
    specializations = models.ManyToManyField(blank=True, related_name='courses', to='lms.specialization', verbose_name='Specializations')
    currency = models.CharField(default='USD', help_text='ISO 4217 code — unified catalog currency (FUSION_DEFAULT_CURRENCY).', max_length=3, verbose_name='Currency')

    # Reconstructed admin panels (the original panel layout lived in the
    # model source, not in migrations). References only migration fields.
    panels = [
        FieldPanel('title'),
        FieldPanel('slug'),
        FieldPanel('short_description'),
        FieldPanel('description'),
        FieldPanel('overview'),
        FieldPanel('image'),
        FieldPanel('header_image'),
        FieldPanel('instructor'),
        FieldPanel('categories'),
        FieldPanel('tags'),
        FieldPanel('price'),
        FieldPanel('original_price'),
        FieldPanel('discount_percentage'),
        FieldPanel('discount_until'),
        FieldPanel('tax_percentage'),
        FieldPanel('coupon'),
        FieldPanel('language'),
        FieldPanel('difficulty_level'),
        FieldPanel('duration'),
        FieldPanel('publication_date'),
        FieldPanel('is_published'),
        FieldPanel('is_featured'),
        FieldPanel('is_active'),
        FieldPanel('has_certificate'),
        FieldPanel('pass_percentage'),
        FieldPanel('canonical_url'),
    ]

    # ── Derived pricing (the view layer reads these; they were lost with the
    # original model source and are recomputed from the migration fields) ──
    @property
    def is_free(self) -> bool:
        return not self.final_price or self.final_price <= 0

    @property
    def current_price(self) -> Decimal:
        """Price the student actually pays: ``final_price`` when set, else
        the discounted base price."""
        if self.final_price and self.final_price > 0:
            return self.final_price
        if self.discount_percentage and self.price:
            return (self.price * (Decimal('100') - self.discount_percentage) / Decimal('100')).quantize(Decimal('0.01'))
        return self.price or Decimal('0.00')

    @property
    def discount_amount(self) -> Decimal:
        return max(Decimal('0.00'), (self.original_price or Decimal('0.00')) - self.current_price)

    @property
    def has_discount(self) -> bool:
        return self.discount_amount > 0

    @property
    def average_rating(self) -> float:
        """Mean displayed review rating (0 when the course has none)."""
        reviews = getattr(self, "reviews", None)
        if reviews is None:
            return 0.0
        ratings = [r.rating for r in reviews.filter(is_displayed=True) if r.rating is not None]
        return round(sum(ratings) / len(ratings), 2) if ratings else 0.0

    @property
    def reviews_count(self) -> int:
        reviews = getattr(self, "reviews", None)
        return reviews.filter(is_displayed=True).count() if reviews is not None else 0

    @property
    def url(self) -> str:
        """Public storefront path for the course detail page."""
        from django.urls import NoReverseMatch, reverse

        try:
            return reverse("learning:course", kwargs={"slug": self.slug})
        except NoReverseMatch:
            return f"/learning/course/{self.slug}/"

    class Meta:
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        ordering = ['-publication_date', '-created_at']
