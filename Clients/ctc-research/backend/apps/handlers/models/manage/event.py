"""Reconstructed from migrations — original source missing from checkout."""

import uuid
from decimal import Decimal

import django.db.models.deletion
import taggit.managers
import wagtail.fields
from django.conf import settings
from django.db import models


class Event(models.Model):
    class EventType(models.TextChoices):
        WORKSHOP = 'workshop', 'Workshop'
        SEMINAR = 'seminar', 'Seminar'
        CONFERENCE = 'conference', 'Conference'
        WEBINAR = 'webinar', 'Webinar'
        MEETUP = 'meetup', 'Meetup'
        # Where it happens. ``in_person`` is the located/venue event, ``hybrid``
        # runs in a room and online at once; ``webinar`` above is online-only.
        IN_PERSON = 'in_person', 'In person'
        HYBRID = 'hybrid', 'Hybrid'
        OTHER = 'other', 'Other'

    class LocationMode(models.TextChoices):
        """Normalised *where* dimension, derived from the type + flags."""

        ONLINE = 'online', 'Online'
        IN_PERSON = 'in_person', 'In person'
        HYBRID = 'hybrid', 'Hybrid'

    id = models.UUIDField(default=uuid.uuid4, editable=False, help_text='Unique identifier', primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, help_text='Creation timestamp')
    updated_at = models.DateTimeField(auto_now=True, help_text='Last update timestamp')
    title = models.CharField(max_length=200, verbose_name='Event Title')
    slug = models.SlugField(max_length=80, unique=True, null=True, blank=True, help_text='URL key for the public event page; generated from the title.', verbose_name='Slug')
    description = models.TextField(blank=True, help_text='A short introduction or summary of the event.', verbose_name='Description')
    event_type = models.CharField(choices=EventType.choices, default=EventType.OTHER, max_length=50, verbose_name='Event Type')
    start_date = models.DateTimeField(blank=True, null=True, verbose_name='Start Date')
    end_date = models.DateTimeField(blank=True, null=True, verbose_name='End Date')
    location = models.CharField(blank=True, help_text='Specify venue or online meeting link.', max_length=250, verbose_name='Location')
    content = wagtail.fields.StreamField([('event_section', 75)], blank=True, block_lookup={0: ('wagtail.blocks.CharBlock', (), {'label': 'Event Title', 'max_length': 200, 'required': True}), 1: ('wagtail.blocks.DateBlock', (), {'label': 'Event Date', 'required': False}), 2: ('wagtail.blocks.CharBlock', (), {'help_text': 'Physical or virtual location.', 'label': 'Event Location', 'max_length': 200, 'required': False}), 3: ('wagtail.blocks.RichTextBlock', (), {'features': ['bold', 'italic', 'link', 'h2', 'h3', 'ul', 'ol'], 'label': 'Event Description', 'required': False}), 4: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'label': 'Show Registration', 'required': False}), 5: ('wagtail.blocks.CharBlock', (), {'default': 'Register Now', 'label': 'Registration Title', 'max_length': 200, 'required': False}), 6: ('wagtail.blocks.RichTextBlock', (), {'label': 'Registration Description', 'required': False}), 7: ('wagtail.blocks.URLBlock', (), {'label': 'Registration URL', 'required': False}), 8: ('wagtail.blocks.DateBlock', (), {'label': 'Registration Deadline', 'required': False}), 9: ('wagtail.blocks.CharBlock', (), {'label': 'Heading Text', 'max_length': 200, 'required': True}), 10: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('h2', 'H2'), ('h3', 'H3'), ('h4', 'H4')], 'label': 'Heading Level'}), 11: ('wagtail.blocks.StructBlock', [[('text', 9), ('level', 10)]], {'icon': 'title', 'label': 'Section Heading'}), 12: ('wagtail.blocks.RichTextBlock', (), {'features': ['bold', 'italic', 'link', 'ul', 'ol'], 'icon': 'pilcrow', 'label': 'Paragraph'}), 13: ('wagtail.images.blocks.ImageChooserBlock', (), {'help_text': 'Upload or select an image.', 'label': 'Image', 'required': True}), 14: ('wagtail.blocks.CharBlock', (), {'help_text': 'Descriptive text for screen readers and SEO.', 'label': 'Alternative Text (Alt Text)', 'max_length': 200, 'required': True}), 15: ('wagtail.blocks.BooleanBlock', (), {'default': True, 'help_text': 'Enable lazy loading for better performance.', 'label': 'Lazy Loading', 'required': False}), 16: ('wagtail.blocks.StructBlock', [[('image', 13), ('alternative_text', 14), ('lazy_loading', 15)]], {'label': 'Image', 'template': 'blocks/media/simple_image.html'}), 17: ('wagtail.blocks.URLBlock', (), {'help_text': 'URL from YouTube, Vimeo, or other embeddable video service.', 'label': 'Embed URL', 'required': False}), 18: ('wagtail.blocks.CharBlock', (), {'help_text': 'Title displayed above or with the video.', 'label': 'Video Title', 'max_length': 200, 'required': False}), 19: ('wagtail.blocks.RichTextBlock', (), {'features': ['bold', 'italic', 'link'], 'help_text': 'Description displayed with the video.', 'label': 'Video Description', 'required': False}), 20: ('wagtail.images.blocks.ImageChooserBlock', (), {'help_text': 'Custom thumbnail image. If not provided, will use service thumbnail.', 'label': 'Thumbnail Image', 'required': False}), 21: ('wagtail.blocks.StructBlock', [[('embed_url', 17), ('video_title', 18), ('video_description', 19), ('thumbnail_image', 20)]], {'label': 'Video', 'template': 'blocks/media/enhanced_video.html'}), 22: ('wagtail.embeds.blocks.EmbedBlock', (), {'help_text': 'Embed video, social media, or other content.', 'label': 'Embedded Media'}), 23: ('wagtail.documents.blocks.DocumentChooserBlock', (), {'label': 'Document'}), 24: ('wagtail.contrib.table_block.blocks.TableBlock', (), {'help_text': 'Add structured data like schedules or pricing.', 'label': 'Table', 'template': 'blocks/partials/enhanced_table.html'}), 25: ('wagtail.blocks.CharBlock', (), {'label': 'Speaker Name', 'max_length': 100, 'required': True}), 26: ('wagtail.blocks.CharBlock', (), {'help_text': 'Position and company/organization.', 'label': 'Speaker Title', 'max_length': 100, 'required': True}), 27: ('wagtail.blocks.RichTextBlock', (), {'features': ['bold', 'italic', 'link'], 'label': 'Biography', 'required': False}), 28: ('wagtail.images.blocks.ImageChooserBlock', (), {'label': 'Speaker Photo', 'required': True}), 29: ('wagtail.blocks.CharBlock', (), {'label': 'Session Title', 'max_length': 200, 'required': False}), 30: ('wagtail.blocks.CharBlock', (), {'help_text': "e.g., '10:00 AM - 11:00 AM'", 'label': 'Session Time', 'max_length': 50, 'required': False}), 31: ('wagtail.blocks.CharBlock', (), {'help_text': 'Room name, stage, or virtual platform.', 'label': 'Session Location', 'max_length': 100, 'required': False}), 32: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('linkedin', 'LinkedIn'), ('twitter', 'Twitter/X'), ('website', 'Website'), ('github', 'GitHub'), ('book', 'Publications')], 'label': 'Platform'}), 33: ('wagtail.blocks.URLBlock', (), {'label': 'URL', 'required': True}), 34: ('wagtail.blocks.StructBlock', [[('platform', 32), ('url', 33)]], {'label': 'Social Link'}), 35: ('wagtail.blocks.ListBlock', (34,), {'label': 'Social Links', 'required': False}), 36: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Highlight as keynote or main speaker.', 'label': 'Featured Speaker', 'required': False}), 37: ('wagtail.blocks.StructBlock', [[('name', 25), ('title', 26), ('bio', 27), ('photo', 28), ('session_title', 29), ('session_time', 30), ('session_location', 31), ('social_links', 35), ('featured_speaker', 36)]], {'label': 'Speaker Profile', 'template': 'blocks/pages/event_speaker.html'}), 38: ('wagtail.blocks.CharBlock', (), {'help_text': "e.g., '9:00 AM - 10:00 AM'", 'label': 'Time', 'max_length': 50, 'required': True}), 39: ('wagtail.blocks.CharBlock', (), {'label': 'Session Title', 'max_length': 200, 'required': True}), 40: ('wagtail.blocks.RichTextBlock', (), {'features': ['bold', 'italic', 'link'], 'label': 'Session Description', 'required': False}), 41: ('wagtail.blocks.CharBlock', (), {'help_text': 'Name of presenter(s).', 'label': 'Speaker(s)', 'max_length': 100, 'required': False}), 42: ('wagtail.blocks.CharBlock', (), {'help_text': 'Room, stage, or virtual location.', 'label': 'Location', 'max_length': 100, 'required': False}), 43: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('keynote', 'Keynote'), ('workshop', 'Workshop'), ('panel', 'Panel Discussion'), ('breakout', 'Breakout Session'), ('networking', 'Networking'), ('break', 'Break'), ('meal', 'Meal')], 'label': 'Session Type', 'required': False}), 44: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('slides', 'Presentation Slides'), ('video', 'Recording'), ('document', 'Document'), ('link', 'External Link')], 'label': 'Resource Type'}), 45: ('wagtail.blocks.CharBlock', (), {'label': 'Resource Title', 'max_length': 100, 'required': True}), 46: ('wagtail.blocks.URLBlock', (), {'label': 'Resource URL', 'required': True}), 47: ('wagtail.blocks.CharBlock', (), {'label': 'Description', 'max_length': 200, 'required': False}), 48: ('wagtail.blocks.StructBlock', [[('type', 44), ('title', 45), ('url', 46), ('description', 47)]], {'label': 'Resource'}), 49: ('wagtail.blocks.ListBlock', (48,), {'label': 'Session Resources', 'required': False}), 50: ('wagtail.blocks.StructBlock', [[('time', 38), ('title', 39), ('description', 40), ('speaker', 41), ('location', 42), ('session_type', 43), ('resources', 49)]], {'label': 'Schedule Item', 'template': 'blocks/pages/event_schedule_item.html'}), 51: ('wagtail.blocks.TextBlock', (), {'help_text': 'The quoted text.', 'label': 'Quote Text', 'required': True}), 52: ('wagtail.blocks.CharBlock', (), {'help_text': "Who said it (e.g., 'John Doe, CEO of Company').", 'label': 'Citation', 'max_length': 200, 'required': False}), 53: ('wagtail.blocks.URLBlock', (), {'help_text': 'Optional link for the citation.', 'label': 'Citation URL', 'required': False}), 54: ('wagtail.images.blocks.ImageChooserBlock', (), {'help_text': 'Optional photo of the person quoted.', 'label': 'Avatar Image', 'required': False}), 55: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('default', 'Default'), ('large', 'Large Text'), ('border', 'With Border'), ('icon', 'With Quote Icon'), ('highlight', 'Highlighted Background')], 'label': 'Quote Style', 'required': False}), 56: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('left', 'Left Aligned'), ('center', 'Center Aligned'), ('right', 'Right Aligned')], 'label': 'Alignment', 'required': False}), 57: ('wagtail.blocks.BooleanBlock', (), {'default': True, 'label': 'Show Quote Icon', 'required': False}), 58: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('top-left', 'Top Left'), ('top', 'Top Center'), ('left', 'Left Side')], 'label': 'Icon Position', 'required': False}), 59: ('wagtail.blocks.StructBlock', [[('quote_text', 51), ('citation', 52), ('citation_url', 53), ('avatar', 54), ('quote_style', 55), ('alignment', 56), ('quote_icon', 57), ('icon_position', 58)]], {'label': 'Quote', 'template': 'blocks/content/block_quote.html'}), 60: ('wagtail.blocks.RawHTMLBlock', (), {'icon': 'code', 'label': 'Custom HTML'}), 61: ('wagtail.blocks.CharBlock', (), {'label': 'Sponsors Title', 'max_length': 200, 'required': True}), 62: ('wagtail.blocks.StructBlock', [[('image', 13), ('alternative_text', 14), ('lazy_loading', 15)]], {'template': 'blocks/media/simple_image.html'}), 63: ('wagtail.blocks.ListBlock', (62,), {'label': 'Sponsor Logos'}), 64: ('wagtail.blocks.StructBlock', [[('title', 61), ('logos', 63)]], {'icon': 'group', 'label': 'Sponsors Section'}), 65: ('wagtail.blocks.CharBlock', (), {'label': 'FAQ Title', 'max_length': 200, 'required': True}), 66: ('wagtail.blocks.CharBlock', (), {'label': 'Question', 'max_length': 200, 'required': True}), 67: ('wagtail.blocks.RichTextBlock', (), {'features': ['bold', 'italic', 'link', 'ul', 'ol'], 'label': 'Answer', 'required': True}), 68: ('wagtail.blocks.StructBlock', [[('question', 66), ('answer', 67)]], {'label': 'FAQ Item'}), 69: ('wagtail.blocks.ListBlock', (68,), {'label': 'FAQ Items'}), 70: ('wagtail.blocks.StructBlock', [[('title', 65), ('items', 69)]], {'icon': 'help', 'label': 'FAQ Section'}), 71: ('wagtail.blocks.StreamBlock', [[('heading', 11), ('paragraph', 12), ('image', 16), ('video', 21), ('embed', 22), ('document', 23), ('table', 24), ('speaker', 37), ('schedule', 50), ('quote', 59), ('html', 60), ('sponsors', 64), ('faq', 70)]], {'help_text': 'Add content sections for the event.', 'label': 'Event Content'}), 72: ('wagtail.blocks.ChoiceBlock', [], {'choices': [('standard', 'Standard Layout'), ('sidebar', 'Sidebar Layout'), ('timeline', 'Timeline Layout'), ('cards', 'Card Layout')], 'label': 'Layout Style', 'required': False}), 73: ('wagtail.blocks.BooleanBlock', (), {'default': False, 'help_text': 'Generate table of contents from headings.', 'label': 'Show Table of Contents', 'required': False}), 74: ('wagtail.blocks.BooleanBlock', (), {'default': True, 'label': 'Show Share Buttons', 'required': False}), 75: ('wagtail.blocks.StructBlock', [[('event_title', 0), ('event_date', 1), ('event_location', 2), ('event_description', 3), ('show_registration', 4), ('registration_title', 5), ('registration_description', 6), ('registration_url', 7), ('registration_deadline', 8), ('content_sections', 71), ('layout_style', 72), ('show_toc', 73), ('show_share', 74)]], {})}, help_text='Flexible content layout for this event.', verbose_name='Event Content')
    is_visible = models.BooleanField(default=True, help_text='Controls whether this event is visible on the site.', verbose_name='Is Visible')
    is_active = models.BooleanField(default=True, help_text='Mark this event as active or archived.', verbose_name='Is Active')

    # ── Publishing lifecycle ──────────────────────────────────────────────
    class EventStatus(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PENDING_REVIEW = 'pending_review', 'Pending review'
        PUBLISHED = 'published', 'Published'
        CANCELLED = 'cancelled', 'Cancelled'

    status = models.CharField(
        choices=EventStatus.choices,
        default=EventStatus.DRAFT,
        max_length=20,
        help_text='Publication lifecycle state.',
        verbose_name='Status',
    )
    submitted_at = models.DateTimeField(
        blank=True, null=True, help_text='When the organizer submitted for review.', verbose_name='Submitted at'
    )
    published_at = models.DateTimeField(
        blank=True, null=True, help_text='When the event was first published.', verbose_name='Published at'
    )
    cancelled_at = models.DateTimeField(
        blank=True, null=True, help_text='When the event was cancelled.', verbose_name='Cancelled at'
    )
    review_note = models.TextField(
        blank=True, help_text='Staff review note (rejection feedback, conditions).', verbose_name='Review note'
    )
    status_changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=django.db.models.deletion.SET_NULL,
        related_name='event_status_changes',
        help_text='Staff member who last changed the status.', verbose_name='Status changed by',
    )

    # ── Registration / ticketing ────────────────────────────────────────
    # Registration is built on top of this snippet model; the fields below are
    # the small amount of event-level configuration the checkout needs. Prices
    # and per-tier capacity live on ``events.TicketType`` (see
    # ``apps.pages.events``) so this model stays a plain content snippet.
    is_free = models.BooleanField(
        default=False,
        help_text='Admit everyone for free, even when priced tickets exist.',
        verbose_name='Is Free',
    )
    capacity = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Total seats for the event; empty = unlimited.',
        verbose_name='Capacity',
    )
    min_quantity = models.PositiveIntegerField(
        default=1,
        help_text='Smallest number of seats a single registration may buy.',
        verbose_name='Minimum seats per registration',
    )
    timezone = models.CharField(
        max_length=64,
        blank=True,
        default='',
        help_text='IANA time zone for the dates, e.g. Europe/Stockholm.',
        verbose_name='Time zone',
    )
    is_online = models.BooleanField(
        default=False,
        help_text='The event is attended remotely.',
        verbose_name='Is online',
    )
    online_join_url = models.URLField(
        blank=True,
        default='',
        help_text='Where registered attendees join online.',
        verbose_name='Online join URL',
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=django.db.models.deletion.SET_NULL,
        related_name='organized_events',
        help_text='The account that posted this event (set when it was created from a profile).',
        verbose_name='Organizer',
    )
    tags = taggit.managers.TaggableManager(blank=True, help_text='A comma-separated list of tags.', through='taggit.TaggedItem', to='taggit.Tag', verbose_name='Tags')

    class Meta:
        verbose_name = 'Event'
        verbose_name_plural = 'Events'
        ordering = ['-start_date', 'title']

    def save(self, *args, **kwargs):
        """Keep a stable, unique slug and keep ``is_online`` consistent.

        The public detail route (``/events/<slug>/`` and
        ``/apis/events/<slug>/``) keys on the slug, so existing links must not
        change when the title is edited later.

        ``is_online`` is a Phase-2 column that checkout still reads; the type
        now carries the same information, so normalise the pair on write
        instead of letting the two disagree.

        ``is_visible`` and ``is_active`` are derived from ``status`` so the
        public site never shows drafts or cancelled events.
        """
        self.sync_online_flag()
        self._sync_visibility_from_status()
        if not self.slug:
            from django.utils.text import slugify

            base = slugify(self.title)[:70] or f"event-{uuid.uuid4().hex[:8]}"
            slug, attempt = base, 2
            query = Event.objects.exclude(pk=self.pk)
            while query.filter(slug=slug).exists():
                slug = f"{base}-{attempt}"
                attempt += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def _sync_visibility_from_status(self) -> None:
        """Derive ``is_visible`` / ``is_active`` from ``status``."""
        if self.status == self.EventStatus.PUBLISHED:
            self.is_visible = True
            self.is_active = True
        elif self.status == self.EventStatus.CANCELLED:
            self.is_visible = False
            self.is_active = False
        else:  # DRAFT or PENDING_REVIEW
            self.is_visible = False
            self.is_active = True

    # ── Derived values used by the registration API ─────────────────────
    def sync_online_flag(self) -> None:
        """Align ``is_online`` with ``event_type`` before the row is written."""
        if self.event_type == self.EventType.IN_PERSON:
            self.is_online = False
        elif self.event_type in {self.EventType.WEBINAR, self.EventType.HYBRID}:
            self.is_online = True

    @property
    def location_mode(self) -> str:
        """``online`` / ``in_person`` / ``hybrid`` — what the UI filters on.

        The type wins when it says something explicit; older rows keep their
        meaning through ``is_online``.
        """
        if self.event_type == self.EventType.HYBRID:
            return self.LocationMode.HYBRID
        if self.event_type == self.EventType.IN_PERSON:
            return self.LocationMode.IN_PERSON
        if self.event_type == self.EventType.WEBINAR:
            return self.LocationMode.ONLINE
        if self.is_online:
            return self.LocationMode.HYBRID if self.location else self.LocationMode.ONLINE
        return self.LocationMode.IN_PERSON

    @property
    def event_type_label(self) -> str:
        """Human label for the current type (serializers and badges)."""
        return self.get_event_type_display()

    @property
    def short_description(self) -> str:
        """Card-sized summary: the description's first sentences, not HTML."""
        text = ' '.join((self.description or '').split())
        if len(text) <= 240:
            return text
        return f"{text[:240].rsplit(' ', 1)[0]}…"

    @property
    def capped(self) -> bool:
        """True when the event has a finite number of seats."""
        return self.capacity is not None

    @property
    def current_price(self) -> Decimal:
        """Lowest active ticket price (``0`` when the event has no tickets)."""
        from apps.pages.events.models import TicketType

        price = (
            TicketType.objects.filter(event=self, is_active=True)
            .order_by('price')
            .values_list('price', flat=True)
            .first()
        )
        return Decimal(str(price)) if price is not None else Decimal('0')

    def __str__(self) -> str:
        return self.title


class EventTranslation(models.Model):
    id = models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')
    language = models.CharField(choices=[('en', 'English'), ('sv', 'Swedish'), ('fr', 'French'), ('de', 'German'), ('es', 'Spanish'), ('ar', 'Arabic'), ('pt-br', 'Portuguese (Brazil)')], max_length=10, verbose_name='Language')
    title = models.CharField(blank=True, help_text='Translated event title. Empty uses the canonical title.', max_length=200)
    description = models.TextField(blank=True, help_text='Translated event description. Empty uses the canonical description.')
    location = models.CharField(blank=True, help_text='Translated venue or meeting location. Empty uses the canonical location.', max_length=250)
    updated_at = models.DateTimeField(auto_now=True)
    event = models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='translations', to='handlers.event', verbose_name='Event')

    class Meta:
        verbose_name = 'Event translation'
        verbose_name_plural = 'Event translations'
        ordering = ['event_id', 'language']
        constraints = [models.UniqueConstraint(fields=('event', 'language'), name='unique_handlers_event_translation')]
