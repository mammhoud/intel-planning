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

class TeamPage(django_fusion.routes.pages.mixins.WagtailPageMixin, wagtail.models.Page):
    template = "base_page.html"
    template_name = "team/main.html"
    fragment_name = "team.main"
    page_ptr = models.OneToOneField(auto_created=True, on_delete=django.db.models.deletion.CASCADE, parent_link=True, primary_key=True, serialize=False, to='wagtailcore.page')
    show_page_at_footer = models.BooleanField(default=False, help_text='If enabled, this page will appear as a link in the footer menu.', verbose_name='Show Page at Footer')
    head = wagtail.fields.StreamField([('page_title', 3)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'label': 'Page Title Background', 'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'Page Title', 'max_length': 200, 'required': True}), 2: ('wagtail.blocks.CharBlock', (), {'default': 'Home', 'label': 'Breadcrumb Home Text', 'max_length': 50}), 3: ('wagtail.blocks.StructBlock', [[('page_title_background', 0), ('page_title', 1), ('breadcrumb_home_text', 2)]], {'icon': 'address-card', 'label': 'Page Title Section'})}, max_length=1, null=True, verbose_name='Header Section')
    body = wagtail.fields.StreamField([('team_section', 18)], blank=True, block_lookup={0: ('wagtail.blocks.CharBlock', (), {'help_text': 'Section title', 'label': 'Title', 'max_length': 200, 'required': False}), 1: ('wagtail.blocks.CharBlock', (), {'help_text': 'Section subtitle', 'label': 'Subtitle', 'max_length': 300, 'required': False}), 2: ('wagtail.images.blocks.ImageChooserBlock', (), {'label': 'Photo', 'template': 'blocks/media/image_lite.html'}), 3: ('wagtail.blocks.CharBlock', (), {'help_text': 'Full name', 'label': 'Name', 'max_length': 100, 'required': True}), 4: ('wagtail.blocks.CharBlock', (), {'help_text': 'Job position/role', 'label': 'Position', 'max_length': 100, 'required': True}), 5: ('wagtail.blocks.URLBlock', (), {'help_text': 'Facebook profile URL', 'label': 'Facebook URL', 'required': False}), 6: ('wagtail.blocks.URLBlock', (), {'help_text': 'Twitter/X profile URL', 'label': 'Twitter URL', 'required': False}), 7: ('wagtail.blocks.URLBlock', (), {'help_text': 'LinkedIn profile URL', 'label': 'LinkedIn URL', 'required': False}), 8: ('wagtail.blocks.EmailBlock', (), {'help_text': 'Email address', 'label': 'Email', 'required': False}), 9: ('wagtail.blocks.CharBlock', (), {'help_text': 'Phone number', 'label': 'Phone', 'max_length': 20, 'required': False}), 10: ('wagtail.blocks.TextBlock', (), {'help_text': 'Short biography', 'label': 'Bio', 'max_length': 500, 'required': False}), 11: ('wagtail.blocks.CharBlock', (), {'label': 'Skill Name', 'required': True}), 12: ('wagtail.blocks.IntegerBlock', (), {'label': 'Percentage', 'max_value': 100, 'min_value': 0, 'required': True}), 13: ('wagtail.blocks.StructBlock', [[('name', 11), ('percentage', 12)]], {'label': 'Skill'}), 14: ('wagtail.blocks.ListBlock', (13,), {'help_text': 'Add skills for this team member', 'label': 'Skills', 'required': False}), 15: ('wagtail.blocks.IntegerBlock', (), {'default': 1, 'help_text': 'Display order (lower numbers first)', 'label': 'Order', 'required': False}), 16: ('wagtail.blocks.StructBlock', [[('photo', 2), ('name', 3), ('position', 4), ('facebook', 5), ('twitter', 6), ('linkedin', 7), ('email', 8), ('phone', 9), ('bio', 10), ('skills', 14), ('order', 15)]], {'icon': 'user-tie', 'label': 'Team Member'}), 17: ('wagtail.blocks.ListBlock', (16,), {'help_text': 'Add team members', 'label': 'Team Members', 'required': False}), 18: ('wagtail.blocks.StructBlock', [[('title', 0), ('subtitle', 1), ('team_members', 17)]], {'icon': 'users', 'label': 'Team Section', 'template': 'blocks/team_section.html'})}, help_text='Add team sections to the page', verbose_name='Page Content')

    class Meta:
        verbose_name = 'Team Page'
        verbose_name_plural = 'Team Pages'
