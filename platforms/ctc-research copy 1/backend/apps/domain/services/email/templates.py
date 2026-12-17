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

class EmailTemplate(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    name = models.CharField(db_index=True, help_text='Template name for internal reference', max_length=255, unique=True)
    subject = models.CharField(help_text='Email subject (for simple usage, use subject_template for dynamic content)', max_length=255)
    html_content = models.TextField(help_text='HTML email content')
    text_content = models.TextField(blank=True, help_text='Plain text fallback content')
    description = models.TextField(blank=True, help_text='Template description')
    is_active = models.BooleanField(db_index=True, default=True, help_text='Whether this template can be used')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    go_live_at = models.DateTimeField(blank=True, help_text='Schedule template to become active at this date/time', null=True)
    expire_at = models.DateTimeField(blank=True, help_text='Schedule template to expire at this date/time', null=True)
    template_source = models.CharField(choices=[('inline', 'Inline Content'), ('file', 'Uploaded Files'), ('path', 'Template Path'), ('external', 'External URL')], default='inline', help_text='Where the template content comes from', max_length=20)
    template_path = models.CharField(blank=True, help_text="Django template path (e.g., 'emails/newsletter.html')", max_length=255)
    external_url = models.URLField(blank=True, help_text='External URL to fetch template from')
    subject_template = models.CharField(blank=True, help_text='Subject template with variables like {{ title }}, {{ user_name }}', max_length=255)
    preview_text = models.CharField(blank=True, help_text='Preview text shown in email clients', max_length=255)
    html_file = models.FileField(blank=True, help_text='Upload HTML template file', null=True, upload_to='email_templates/html/%Y/%m/%d/')
    css_file = models.FileField(blank=True, help_text='Upload CSS stylesheet file', null=True, upload_to='email_templates/css/%Y/%m/%d/')
    css_content = models.TextField(blank=True, help_text='Inline CSS styles')
    template_type = models.CharField(choices=[('invitation', 'Invitation'), ('notification', 'Notification'), ('newsletter', 'Newsletter'), ('transactional', 'Transactional'), ('welcome', 'Welcome'), ('password_reset', 'Password Reset'), ('order_confirmation', 'Order Confirmation'), ('system_alert', 'System Alert'), ('campaign', 'Campaign'), ('promotional', 'Promotional'), ('abandoned_cart', 'Abandoned Cart'), ('receipt', 'Receipt'), ('feedback', 'Feedback'), ('announcement', 'Announcement')], default='notification', help_text='Template category', max_length=50)
    language = models.CharField(choices=[('en', 'English'), ('es', 'Spanish'), ('fr', 'French'), ('de', 'German'), ('it', 'Italian'), ('pt', 'Portuguese'), ('ru', 'Russian'), ('zh', 'Chinese'), ('ja', 'Japanese'), ('ar', 'Arabic'), ('ko', 'Korean'), ('hi', 'Hindi'), ('tr', 'Turkish'), ('nl', 'Dutch'), ('pl', 'Polish')], default='en', help_text='Template language', max_length=10)
    version = models.PositiveIntegerField(default=1, help_text='Template version number')
    is_default = models.BooleanField(default=False, help_text='Mark as default template for this type')
    is_system = models.BooleanField(default=False, help_text='System templates cannot be deleted')
    is_draft = models.BooleanField(default=False, help_text='Draft templates are not available for use')
    reply_to_email = models.EmailField(blank=True, help_text='Reply-to address', max_length=254)
    from_email = models.EmailField(blank=True, help_text='Sender email address', max_length=254)
    from_name = models.CharField(blank=True, help_text='Sender display name', max_length=100)
    unsubscribe_url = models.URLField(blank=True, help_text='Unsubscribe link')
    category = models.CharField(blank=True, help_text='Category for grouping templates', max_length=100)
    tags = models.JSONField(blank=True, default=list, help_text='Tags for filtering and organizing')
    slug = models.SlugField(blank=True, help_text='URL-friendly identifier', max_length=200)
    cache_key = models.CharField(blank=True, help_text='Auto-generated cache key', max_length=100)
    last_rendered = models.DateTimeField(blank=True, help_text='When template was last rendered', null=True)
    render_count = models.PositiveIntegerField(default=0, help_text='Number of times template has been rendered')
    open_rate = models.FloatField(default=0.0, help_text='Historical open rate percentage')
    click_rate = models.FloatField(default=0.0, help_text='Historical click rate percentage')
    conversion_rate = models.FloatField(default=0.0, help_text='Historical conversion rate percentage')
    bounce_rate = models.FloatField(default=0.0, help_text='Historical bounce rate percentage')

    class Meta:
        db_table = 'ca_email_template'
        ordering = ['template_type', 'name', 'version']
        indexes = [models.Index(fields=['template_type', 'is_active'], name='ca_email_te_templat_03fa9c_idx'), models.Index(fields=['language', 'is_active'], name='ca_email_te_languag_5cde38_idx'), models.Index(fields=['is_default', 'is_active'], name='ca_email_te_is_defa_c442f6_idx'), models.Index(fields=['template_source'], name='ca_email_te_templat_65e08b_idx'), models.Index(fields=['cache_key'], name='ca_email_te_cache_k_19f4dd_idx'), models.Index(fields=['go_live_at'], name='ca_email_te_go_live_c877b0_idx'), models.Index(fields=['expire_at'], name='ca_email_te_expire__7b379b_idx'), models.Index(fields=['category'], name='ca_email_te_categor_8b1c87_idx'), models.Index(fields=['is_draft', 'is_active'], name='ca_email_te_is_draf_f0629a_idx')]
        constraints = [models.UniqueConstraint(condition=models.Q(('is_default', True)), fields=('template_type', 'language', 'version'), name='ca_unique_default_template_per_type_language_version')]
