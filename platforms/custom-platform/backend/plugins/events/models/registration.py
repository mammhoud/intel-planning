"""Event registration models.

The registrable layer on top of ``apps.domain.handlers.models.manage_event.Event``:

- ``TicketType``            — what a seat costs and how many exist
- ``EventRegistration``     — one person's registration for one event
- ``RegistrationAttendee``  — who the registration is actually for
- ``EventAuditLog``         — immutable audit trail for lifecycle changes
- ``EventDailyMetric``      — daily conversion funnel metrics per event

Money fields are **snapshots** taken at registration time: changing a
ticket's price later never rewrites history. The payment itself lives in
``apps.events.payments`` (or equivalent) and points at an ``EventRegistration``
through its generic target, so this app owns no card/webhook state of its own.
"""

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.domain.handlers.models.manage_event import Event

#: Statuses that hold a seat (counted against capacity).
SEAT_HOLDING_STATUSES = ("pending", "confirmed")

#: Statuses considered live for the participant (double-registration guard).
ACTIVE_STATUSES = ("pending", "confirmed", "waitlisted")


class TicketType(models.Model):
    """A priced, optionally capacity-limited ticket for an event.

    An event with no ticket types is a free event: checkout needs no
    payment and confirms immediately.
    """

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="ticket_types",
        help_text=_("Event this ticket belongs to"),
    )
    name = models.CharField(max_length=100, help_text=_("Ticket name, e.g. Standard"))
    description = models.TextField(blank=True, help_text=_("What this ticket includes"))
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_("Price per seat in the event currency (0 = free)"),
    )
    currency = models.CharField(
        max_length=3,
        default="USD",
        help_text=_("ISO 4217 currency code"),
    )
    capacity = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text=_("Seats available on this ticket; empty = unlimited"),
    )
    sales_start = models.DateTimeField(
        null=True, blank=True, help_text=_("Sales open at this time (empty = immediate)")
    )
    sales_end = models.DateTimeField(
        null=True, blank=True, help_text=_("Sales close at this time (empty = never)")
    )
    is_active = models.BooleanField(default=True, help_text=_("Offered at checkout"))
    sort_order = models.PositiveIntegerField(default=0, help_text=_("Display order"))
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
        """Seats already held by pending/confirmed registrations."""
        return (
            self.registrations.filter(status__in=SEAT_HOLDING_STATUSES).aggregate(
                total=models.Sum("quantity")
            )["total"]
            or 0
        )

    @property
    def seats_remaining(self) -> int | None:
        """Seats left, or ``None`` when the ticket is unlimited."""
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

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations",
        help_text=_("Event registered for"),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="event_registrations",
        help_text=_("Account that owns this registration"),
    )
    ticket = models.ForeignKey(
        TicketType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registrations",
        help_text=_("Ticket type bought (null for open free entry)"),
    )

    # ── Money snapshot (never recomputed after creation) ───────────────
    quantity = models.PositiveIntegerField(
        default=1, validators=[MinValueValidator(1)], help_text=_("Number of seats")
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_("Price per seat at the moment of registration"),
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_("Total due at the moment of registration"),
    )
    currency = models.CharField(max_length=3, default="USD", help_text=_("ISO 4217 code"))

    # ── State ──────────────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text=_("Registration status"),
    )
    contact_email = models.EmailField(
        blank=True, help_text=_("Where confirmations and receipts go")
    )
    failure_reason = models.TextField(
        blank=True, help_text=_("Why the registration failed or was cancelled")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    hold_expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_(
            "Deadline for a promoted waitlist seat to be paid; empty means no hold."
        ),
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Event Registration")
        verbose_name_plural = _("Event Registrations")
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

    @property
    def payment_transactions(self):
        """Ledger rows pointing at this registration (newest first)."""
        from django.contrib.contenttypes.models import ContentType

        from apps.payments.models import PaymentTransaction

        ct = ContentType.objects.get_for_model(type(self))
        return PaymentTransaction.objects.filter(
            content_type=ct, object_id=str(self.pk)
        ).order_by("-created_at")

    @property
    def completed_payment(self):
        """The transaction that actually collected money, if any."""
        return self.payment_transactions.filter(status="completed").first()


class RegistrationAttendee(models.Model):
    """A named attendee carried by a registration.

    One registration can cover several seats; each seat gets a row so
    badges, dietary needs and access requirements are per person.
    """

    registration = models.ForeignKey(
        EventRegistration,
        on_delete=models.CASCADE,
        related_name="attendees",
        help_text=_("Registration this attendee belongs to"),
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True, help_text=_("Contact for this attendee"))
    role = models.CharField(
        max_length=100, blank=True, help_text=_("e.g. Presenter, Chair, Guest")
    )
    dietary_needs = models.TextField(blank=True, help_text=_("Dietary requirements"))
    access_needs = models.TextField(blank=True, help_text=_("Accessibility requirements"))
    checked_in_at = models.DateTimeField(
        blank=True, null=True, help_text=_("When the attendee was checked in.")
    )
    checked_in_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.deletion.SET_NULL,
        help_text=_("Staff member who checked the attendee in."),
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = _("Registration Attendee")
        verbose_name_plural = _("Registration Attendees")

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()


class EventAuditLog(models.Model):
    """Immutable audit trail for event lifecycle changes and staff actions."""

    class Action(models.TextChoices):
        CREATED = "created", "Created"
        SUBMITTED = "submitted", "Submitted for review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        PUBLISHED = "published", "Published"
        UNPUBLISHED = "unpublished", "Unpublished"
        CANCELLED = "cancelled", "Cancelled"
        DUPLICATED = "duplicated", "Duplicated"
        EDITED = "edited", "Edited"
        CHECK_IN = "check_in", "Attendee checked in"
        REFUND = "refund", "Refund issued"
        EMAIL_SENT = "email_sent", "Notification email sent"

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="audit_logs",
        help_text=_("Event this log entry relates to."),
    )
    registration = models.ForeignKey(
        EventRegistration,
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name="audit_logs",
        help_text=_("Registration this log entry relates to, if any."),
    )
    action = models.CharField(
        choices=Action.choices,
        max_length=30,
        help_text=_("Action that was performed."),
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.deletion.SET_NULL,
        help_text=_("Staff member who performed the action."),
    )
    note = models.TextField(
        blank=True, help_text=_("Human-readable note about the action.")
    )
    metadata = models.JSONField(
        default=dict, blank=True, help_text=_("Structured data about the change.")
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Event audit log")
        verbose_name_plural = _("Event audit logs")

    def __str__(self) -> str:
        return f"{self.get_action_display()} — {self.event} ({self.created_at:%Y-%m-%d %H:%M})"


class EventDailyMetric(models.Model):
    """Daily conversion funnel metrics per event.

    One row per event per day. Counters are incremented atomically (F())
    so concurrent requests never double-count.
    """

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="daily_metrics",
        help_text=_("Event this metric row belongs to."),
    )
    date = models.DateField(
        help_text=_("Calendar date these counters cover."),
    )
    views = models.PositiveIntegerField(
        default=0, help_text=_("Public detail-page views for this date.")
    )
    checkout_starts = models.PositiveIntegerField(
        default=0, help_text=_("Checkout POSTs started for this date.")
    )
    registrations = models.PositiveIntegerField(
        default=0, help_text=_("Registrations created for this date.")
    )
    revenue = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        help_text=_("Gross revenue collected for this date."),
    )

    class Meta:
        ordering = ["-date"]
        verbose_name = _("Event daily metric")
        verbose_name_plural = _("Event daily metrics")
        constraints = [
            models.UniqueConstraint(
                fields=["event", "date"],
                name="unique_event_daily_metric",
            )
        ]

    def __str__(self) -> str:
        return f"{self.event} — {self.date} (views={self.views}, regs={self.registrations})"
