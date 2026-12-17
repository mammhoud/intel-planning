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

class GlobalSettings(wagtail.models.preview.PreviewableMixin, models.Model, modelsearch.index.Indexed):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    live = models.BooleanField(default=True, editable=False, verbose_name='live')
    has_unpublished_changes = models.BooleanField(default=False, editable=False, verbose_name='has unpublished changes')
    first_published_at = models.DateTimeField(blank=True, db_index=True, null=True, verbose_name='first published at')
    last_published_at = models.DateTimeField(editable=False, null=True, verbose_name='last published at')
    go_live_at = models.DateTimeField(blank=True, null=True, verbose_name='go live date/time')
    expire_at = models.DateTimeField(blank=True, null=True, verbose_name='expiry date/time')
    expired = models.BooleanField(default=False, editable=False, verbose_name='expired')
    phone_number = models.CharField(blank=True, default='+1 800 123 4567', max_length=24, verbose_name='Phone number')
    whatsapp_number = models.CharField(blank=True, default='+1 800 765 4321', help_text='Optional WhatsApp business contact.', max_length=24, verbose_name='WhatsApp number')
    email = models.EmailField(blank=True, default='info@example.com', max_length=254, verbose_name='Email')
    support_email = models.EmailField(blank=True, default='support@example.com', max_length=254, verbose_name='Support Email')
    address = models.TextField(blank=True, default='123 Innovation Drive, San Francisco, CA 94105', verbose_name='Address')
    google_maps_link = models.URLField(blank=True, help_text='Optional map link for location directions.', verbose_name='Google Maps Link')
    organisation_url = models.URLField(blank=True, default='https://www.ctchub.com', verbose_name='Organisation URL')
    additional_info = models.TextField(blank=True, default='Open Monday – Friday, 9:00am – 6:00pm (PST).', verbose_name='Additional Information')
    social_links = wagtail.fields.StreamField([('link', 10)], blank=True, block_lookup={0: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('linkedin', 'LinkedIn'), ('twitter', 'Twitter/X'), ('facebook', 'Facebook'), ('instagram', 'Instagram'), ('github', 'GitHub'), ('youtube', 'YouTube'), ('whatsapp', 'WhatsApp'), ('telegram', 'Telegram'), ('portfolio', 'Portfolio'), ('website', 'Personal Website'), ('other', 'Other Platform')], 'label': 'Platform'}), 1: ('wagtail.blocks.CharBlock', (), {'help_text': 'Your username on this platform', 'label': 'Username/Handle', 'required': False}), 2: ('wagtail.blocks.URLBlock', (), {'help_text': 'Full URL to your profile (auto-generated if blank)', 'label': 'Profile URL', 'required': False}), 3: ('wagtail.blocks.CharBlock', (), {'help_text': "If 'Other Platform' is selected, specify the platform name", 'label': 'Custom Platform Name', 'max_length': 50, 'required': False}), 4: ('wagtail.blocks.CharBlock', (), {'help_text': 'Auto-generated display name', 'label': 'Platform Display Name', 'required': False}), 5: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Mark as primary profile for this platform', 'label': 'Primary Profile', 'required': False}), 6: ('wagtail.blocks.BooleanBlock', (), {'default': True, 'help_text': 'Show this profile publicly', 'label': 'Public Profile', 'required': False}), 7: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Mark as verified if confirmed', 'label': 'Verified', 'required': False}), 8: ('wagtail.blocks.CharBlock', (), {'default': '', 'help_text': 'Optional CSS class for custom icons (e.g., FontAwesome classes).', 'label': 'Icon CSS Class', 'required': False}), 9: ('wagtail.blocks.TextBlock', (), {'help_text': 'Additional notes about this profile', 'label': 'Notes', 'required': False}), 10: ('wagtail.blocks.StructBlock', [[('platform', 0), ('username', 1), ('profile_url', 2), ('custom_platform', 3), ('platform_display', 4), ('is_primary', 5), ('is_public', 6), ('verified', 7), ('icon_class', 8), ('notes', 9)]], {})}, help_text='Add links to your social media profiles', verbose_name='Social links')
    favicon = models.ForeignKey(blank=True, help_text='Small icon used in browser tabs and bookmarks.', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='wagtailimages.image', verbose_name='Favicon')
    latest_revision = models.ForeignKey(blank=True, editable=False, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='wagtailcore.revision', verbose_name='latest revision')
    live_revision = models.ForeignKey(blank=True, editable=False, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='wagtailcore.revision', verbose_name='live revision')
    logo = models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to='wagtailimages.image', verbose_name='Logo')

    class Meta:
        verbose_name = 'Global Settings'
        verbose_name_plural = 'Global Settings'
