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

class EventPage(django_fusion.routes.pages.mixins.WagtailPageMixin, wagtail.models.Page):
    template = "events/event_page.html"
    page_ptr = models.OneToOneField(auto_created=True, on_delete=django.db.models.deletion.CASCADE, parent_link=True, primary_key=True, serialize=False, to='wagtailcore.page')
    show_page_at_footer = models.BooleanField(default=False, help_text='If enabled, this page will appear as a link in the footer menu.', verbose_name='Show Page at Footer')
    header_section = wagtail.fields.StreamField([('hero', 4)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'Subtitle', 'max_length': 255, 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'label': 'Title', 'max_length': 255, 'required': True}), 3: ('wagtail.blocks.RichTextBlock', (), {'label': 'Intro Text', 'required': False}), 4: ('wagtail.blocks.StructBlock', [[('background_image', 0), ('subtitle', 1), ('title', 2), ('intro_text', 3)]], {'icon': 'id-card', 'label': 'Header Section'})}, verbose_name='Header Section')
    cta_section = wagtail.fields.StreamField([('cta', 5)], blank=True, block_lookup={0: ('wagtail.images.blocks.ImageChooserBlock', (), {'template': 'blocks/media/image_lite.html'}), 1: ('wagtail.blocks.CharBlock', (), {'label': 'CTA Title', 'max_length': 200, 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'label': 'CTA Subtitle', 'max_length': 255, 'required': False}), 3: ('wagtail.blocks.CharBlock', (), {'label': 'Button Text', 'max_length': 50, 'required': False}), 4: ('wagtail.blocks.PageChooserBlock', (), {'label': 'Button Link', 'required': False}), 5: ('wagtail.blocks.StructBlock', [[('background_image', 0), ('title', 1), ('subtitle', 2), ('button_text', 3), ('button_link', 4)]], {'icon': 'bullhorn', 'label': 'Call To Action'})}, verbose_name='Call To Action')
    intro_text = wagtail.fields.RichTextField(blank=True, help_text='Short summary or introduction for this page.', verbose_name='Intro Text')
    items_per_page = models.PositiveIntegerField(default=9, help_text='Pagination setting for listed items.', verbose_name='Items per Page')

    def get_listed_items(self):
        """Published events shown in the grid below the page header.

        Events are stored as the ``handlers.Event`` snippet (not as Wagtail
        children), so the page has to query them explicitly; importing lazily
        avoids a model-registry cycle between content pages and handlers.
        """
        from apps.handlers.models.manage.event import Event

        return Event.objects.filter(status='published').order_by(
            "-start_date", "title"
        )

    def get_context(self, request, *args, **kwargs):
        """Expose ``page_items`` + pagination for ``events/includes/events_grid.html``."""
        from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator

        context = super().get_context(request, *args, **kwargs)
        items = self.get_listed_items()
        paginator = Paginator(items, self.items_per_page or 9)
        try:
            page_items = paginator.page(request.GET.get("page"))
        except PageNotAnInteger:
            page_items = paginator.page(1)
        except EmptyPage:
            page_items = paginator.page(paginator.num_pages)
        context.update(
            {
                "page_items": page_items,
                "total_items": paginator.count,
                "has_pagination": paginator.num_pages > 1,
            }
        )
        return context

    class Meta:
        verbose_name = 'Events Page'
        verbose_name_plural = 'Events Pages'
