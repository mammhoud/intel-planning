"""Event, ticket and registration models.

Ported from the Evidara events module and trimmed to what the public events
webapp needs, while keeping every behaviour the frontend depends on:

* ``Event``                 — the event itself (publishing lifecycle, capacity,
                              timezone, online/in-person, organizer, tags)
* ``TicketType``            — priced, optionally capacity-limited ticket tiers
* ``EventRegistration``     — one person's registration (money is a snapshot)
* ``RegistrationAttendee``  — one row per seat, so badges/check-in are per person
* ``EventAuditLog``         — immutable trail of lifecycle + staff actions
* ``EventDailyMetric``      — daily conversion funnel counters per event

No payment-provider state lives here: ``apps.events.payments`` owns the
provider hand-off and registrations store only the authoritative snapshot.
"""

import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _
from taggit.managers import TaggableManager
from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField
from wagtail.snippets.models import register_snippet

#: Statuses that hold a seat (counted against capacity).
SEAT_HOLDING_STATUSES = ("pending", "confirmed")

#: Statuses considered live for the participant (double-registration guard).
ACTIVE_STATUSES = ("pending", "confirmed", "waitlisted")


@register_snippet
class Event(models.Model):
    """A published event with ticketing and registration."""

    class EventType(models.TextChoices):
        WORKSHOP = "workshop", "Workshop"
        SEMINAR = "seminar", "Seminar"
        CONFERENCE = "conference", "Conference"
        WEBINAR = "webinar", "Webinar"
        MEETUP = "meetup", "Meetup"
        IN_PERSON = "in_person", "In person"
        HYBRID = "hybrid", "Hybrid"
        OTHER = "other", "Other"

    class LocationMode(models.TextChoices):
        """Normalised *where* dimension, derived from the type + flags."""

        ONLINE = "online", "Online"
        IN_PERSON = "in_person", "In person"
        HYBRID = "hybrid", "Hybrid"

    class EventStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING_REVIEW = "pending_review", "Pending review"
        PUBLISHED = "published", "Published"
        CANCELLED = "cancelled", "Cancelled"

    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=80, unique=True, null=True, blank=True)
    description = models.TextField(blank=True, help_text=_("Short introduction or summary."))
    body = RichTextField(
        blank=True,
        features=["bold", "italic", "link", "h2", "h3", "ul", "ol"],
        help_text=_("Full session description shown on the event page."),
    )
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text=_("Card and detail hero image."),
    )

    event_type = models.CharField(
        choices=EventType.choices, default=EventType.OTHER, max_length=50
    )
    start_date = models.DateTimeField(blank=True, null=True)
    end_date = models.DateTimeField(blank=True, null=True)
    timezone = models.CharField(
        max_length=64,
        blank=True,
        default="",
        help_text=_("IANA time zone for the dates, e.g. Europe/Stockholm."),
    )
    location = models.CharField(
        max_length=250, blank=True, help_text=_("Venue or online meeting link.")
    )
    is_online = models.BooleanField(default=False)
    online_join_url = models.URLField(
        blank=True, default="", help_text=_("Where registered attendees join online.")
    )

    is_visible = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    status = models.CharField(
        choices=EventStatus.choices,
        default=EventStatus.DRAFT,
        max_length=20,
        help_text=_("Publication lifecycle state."),
    )
    submitted_at = models.DateTimeField(blank=True, null=True)
    published_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    review_note = models.TextField(blank=True)
    status_changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="event_status_changes",
    )

    is_free = models.BooleanField(
        default=False, help_text=_("Admit everyone for free, even when priced tickets exist.")
    )
    capacity = models.PositiveIntegerField(
        null=True, blank=True, help_text=_("Total seats; empty = unlimited.")
    )
    min_quantity = models.PositiveIntegerField(
        default=1, help_text=_("Smallest number of seats per registration.")
    )

    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="organized_events",
    )
    tags = TaggableManager(blank=True, through="taggit.TaggedItem", to="taggit.Tag")

    panels = [
        FieldPanel("title"),
        FieldPanel("slug"),
        FieldPanel("description"),
        FieldPanel("body"),
        FieldPanel("image"),
        FieldPanel("event_type"),
        FieldPanel("status"),
        FieldPanel("start_date"),
        FieldPanel("end_date"),
        FieldPanel("timezone"),
        FieldPanel("location"),
        FieldPanel("is_online"),
        FieldPanel("online_join_url"),
        FieldPanel("is_free"),
        FieldPanel("capacity"),
        FieldPanel("min_quantity"),
        FieldPanel("organizer"),
        FieldPanel("tags"),
    ]

    class Meta:
        verbose_name = _("Event")
        verbose_name_plural = _("Events")
        ordering = ["-start_date", "title"]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        """Keep a stable unique slug, the online flag and visibility in sync."""
        self.sync_online_flag()
        self._sync_visibility_from_status()
        if not self.slug:
            base = slugify(self.title)[:70] or f"event-{uuid.uuid4().hex[:8]}"
            slug, attempt = base, 2
            query = Event.objects.exclude(pk=self.pk)
            while query.filter(slug=slug).exists():
                slug = f"{base}-{attempt}"
                attempt += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def _sync_visibility_from_status(self) -> None:
        if self.status == self.EventStatus.PUBLISHED:
            self.is_visible = True
            self.is_active = True
            if self.published_at is None:
                self.published_at = timezone.now()
        elif self.status == self.EventStatus.CANCELLED:
            self.is_visible = False
            self.is_active = False
            if self.cancelled_at is None:
                self.cancelled_at = timezone.now()
        else:  # DRAFT or PENDING_REVIEW
            self.is_visible = False
            self.is_active = True

    def sync_online_flag(self) -> None:
        if self.event_type == self.EventType.IN_PERSON:
            self.is_online = False
        elif self.event_type in {self.EventType.WEBINAR, self.EventType.HYBRID}:
            self.is_online = True

    @property
    def location_mode(self) -> str:
        """``online`` / ``in_person`` / ``hybrid`` — what the UI filters on."""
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
        return self.get_event_type_display()

    @property
    def short_description(self) -> str:
        """Card-sized summary: the description's first sentences, not HTML."""
        text = " ".join((self.description or "").split())
        if len(text) <= 240:
            return text
        return f"{text[:240].rsplit(' ', 1)[0]}…"

    @property
    def capped(self) -> bool:
        return self.capacity is not None

    @property
    def current_price(self) -> Decimal:
        """Lowest active ticket price (``0`` when the event has no tickets)."""
        price = (
            TicketType.objects.filter(event=self, is_active=True)
            .order_by("price")
            .values_list("price", flat=True)
            .first()
        )
        return Decimal(str(price)) if price is not None else Decimal("0")

    @property
    def seats_remaining(self) -> int | None:
        if self.capacity is None:
            return None
        sold = (
            EventRegistration.objects.filter(event=self, status__in=SEAT_HOLDING_STATUSES)
            .aggregate(total=models.Sum("quantity"))["total"]
            or 0
        )
        return max(0, int(self.capacity - sold))


class TicketType(models.Model):
    """A priced, optionally capacity-limited ticket for an event.

    An event with no ticket types is a free event: checkout needs no payment
    and confirms immediately.
    """

    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="ticket_types"
    )
    name = models.CharField(max_length=100, help_text=_("Ticket name, e.g. Standard"))
    description = models.TextField(blank=True, help_text=_("What this ticket includes"))
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_("Price per seat (0 = free)"),
    )
    currency = models.CharField(max_length=3, default="EUR", help_text=_("ISO 4217 code"))
    capacity = models.PositiveIntegerField(
        null=True, blank=True, help_text=_("Seats on this ticket; empty = unlimited")
    )
    sales_start = models.DateTimeField(null=True, blank=True)
    sales_end = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True, help_text=_("Offered at checkout"))
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "price", "name"]
        verbose_name = _("Ticket type")
        verbose_name_plural = _("Ticket types")
        indexes = [models.Index(fields=["event", "is_active"])]

    def __str__(self) -> str:
        return f"{self.event.title} — {self.name} ({self.price} {self.currency})"

    @property
    def is_free(self) -> bool:
        return self.price <= 0

    @property
    def seats_taken(self) -> int:
        return (
            self.registrations.filter(status__in=SEAT_HOLDING_STATUSES).aggregate(
                total=models.Sum("quantity")
            )["total"]
            or 0
        )

    @property
    def seats_remaining(self) -> int | None:
        if self.capacity is None:
            return None
        return max(self.capacity - self.seats_taken, 0)

    @property
    def sales_open(self) -> bool:
        now = timezone.now()
        if self.sales_start and now < self.sales_start:
            return False
        if self.sales_end and now > self.sales_end:
            return False
        return True


class EventRegistration(models.Model):
    """One person's registration for one event."""

    STATUS_CHOICES = [
        ("pending", _("Pending")),
        ("confirmed", _("Confirmed")),
        ("waitlisted", _("Waitlisted")),
        ("cancelled", _("Cancelled")),
        ("refunded", _("Refunded")),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="event_registrations",
    )
    ticket = models.ForeignKey(
        TicketType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registrations",
    )

    # ── Money snapshot (never recomputed after creation) ───────────────
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default="EUR")

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    contact_email = models.EmailField(blank=True)
    failure_reason = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    hold_expires_at = models.DateTimeField(
        null=True, blank=True, help_text=_("Deadline for a promoted waitlist seat.")
    )

    # Provider hand-off (kept deliberately small — no card data is ever stored).
    payment_provider = models.CharField(max_length=20, blank=True, default="")
    payment_reference = models.CharField(max_length=120, blank=True, default="")
    refunded_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Event registration")
        verbose_name_plural = _("Event registrations")
        indexes = [
            models.Index(fields=["event", "status"]),
            models.Index(fields=["user", "status"]),
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.user} — {self.event.title} ({self.status})"

    @property
    def is_free(self) -> bool:
        return self.total <= 0

    @property
    def is_active(self) -> bool:
        return self.status in ACTIVE_STATUSES


class RegistrationAttendee(models.Model):
    """A named attendee carried by a registration (one row per seat)."""

    registration = models.ForeignKey(
        EventRegistration, on_delete=models.CASCADE, related_name="attendees"
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    role = models.CharField(max_length=100, blank=True, help_text=_("e.g. Presenter, Guest"))
    dietary_needs = models.TextField(blank=True)
    access_needs = models.TextField(blank=True)
    checked_in_at = models.DateTimeField(blank=True, null=True)
    checked_in_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = _("Registration attendee")
        verbose_name_plural = _("Registration attendees")

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()


class EventAuditLog(models.Model):
    """Immutable audit trail for event lifecycle changes and staff actions."""

    class Action(models.TextChoices):
        CREATED = "created", "Created"
        PUBLISHED = "published", "Published"
        UNPUBLISHED = "unpublished", "Unpublished"
        CANCELLED = "cancelled", "Cancelled"
        EDITED = "edited", "Edited"
        CHECK_IN = "check_in", "Attendee checked in"
        REFUND = "refund", "Refund issued"
        EMAIL_SENT = "email_sent", "Notification email sent"

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="audit_logs")
    registration = models.ForeignKey(
        EventRegistration,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(choices=Action.choices, max_length=30)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    note = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Event audit log")
        verbose_name_plural = _("Event audit logs")

    def __str__(self) -> str:
        return f"{self.get_action_display()} — {self.event} ({self.created_at:%Y-%m-%d %H:%M})"


class EventDailyMetric(models.Model):
    """Daily conversion funnel metrics per event (one row per event per day)."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="daily_metrics")
    date = models.DateField()
    views = models.PositiveIntegerField(default=0)
    checkout_starts = models.PositiveIntegerField(default=0)
    registrations = models.PositiveIntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ["-date"]
        verbose_name = _("Event daily metric")
        verbose_name_plural = _("Event daily metrics")
        constraints = [
            models.UniqueConstraint(fields=["event", "date"], name="unique_event_daily_metric")
        ]

    def __str__(self) -> str:
        return f"{self.event} — {self.date} (views={self.views}, regs={self.registrations})"


__all__ = [
    "ACTIVE_STATUSES",
    "Event",
    "EventAuditLog",
    "EventDailyMetric",
    "EventRegistration",
    "RegistrationAttendee",
    "SEAT_HOLDING_STATUSES",
    "TicketType",
]
