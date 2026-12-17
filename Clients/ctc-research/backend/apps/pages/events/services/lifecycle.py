"""Event lifecycle services — submit, approve, publish, cancel, duplicate, waitlist."""

from __future__ import annotations

import logging
from decimal import Decimal

from django.db import transaction as db_transaction
from django.db.models import F, Q
from django.utils import timezone

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import (
    ACTIVE_STATUSES,
    SEAT_HOLDING_STATUSES,
    EventDailyMetric,
    EventRegistration,
)
from apps.pages.events.services.refunds import refund_registration
from apps.pages.events.services.registrations import (
    cancel,
    mark_refunded,
    send_waitlist_promotion_email,
)

logger = logging.getLogger(__name__)

#: How long a promoted paid waitlist seat stays reserved for payment.
WAITLIST_HOLD_MINUTES = 24 * 60


class EventLifecycleError(Exception):
    """An event lifecycle transition was rejected."""


def _require_status(event: Event, allowed: list[str], action: str) -> None:
    if event.status not in allowed:
        raise EventLifecycleError(
            f"Cannot {action} event in status '{event.status}'. "
            f"Expected one of: {', '.join(allowed)}."
        )


def submit_for_review(event: Event, actor=None) -> Event:
    """Move a draft event to pending_review for staff moderation."""
    _require_status(event, ["draft"], "submit for review")
    event.status = "pending_review"
    event.submitted_at = timezone.now()
    event.status_changed_by = actor
    event.save()
    return event


def approve_event(event: Event, actor=None, note: str = "") -> Event:
    """Staff approves a pending_review event → published."""
    _require_status(event, ["pending_review"], "approve")
    event.status = "published"
    event.published_at = timezone.now() if not event.published_at else event.published_at
    event.review_note = note
    event.status_changed_by = actor
    event.save()
    return event


def reject_event(event: Event, actor=None, note: str = "") -> Event:
    """Staff rejects a pending_review event → draft."""
    _require_status(event, ["pending_review"], "reject")
    event.status = "draft"
    event.review_note = note
    event.status_changed_by = actor
    event.save()
    return event


def publish_event(event: Event, actor=None) -> Event:
    """Staff publishes a draft or pending_review event directly."""
    _require_status(event, ["draft", "pending_review"], "publish")
    event.status = "published"
    event.published_at = timezone.now() if not event.published_at else event.published_at
    event.status_changed_by = actor
    event.save()
    return event


def unpublish_event(event: Event, actor=None) -> Event:
    """Staff unpublishes a published event → draft."""
    _require_status(event, ["published"], "unpublish")
    event.status = "draft"
    event.status_changed_by = actor
    event.save()
    return event


def cancel_event(event: Event, actor=None, refund_paid: bool = True, reason: str = "") -> Event:
    """Staff cancels an event; optionally auto-refunds all paid registrations."""
    _require_status(event, ["draft", "pending_review", "published"], "cancel")

    event.status = "cancelled"
    event.cancelled_at = timezone.now()
    event.status_changed_by = actor
    event.save()

    if refund_paid:
        paid = EventRegistration.objects.filter(
            event=event,
            status__in=SEAT_HOLDING_STATUSES,
        ).exclude(total__lte=0)
        for reg in paid:
            try:
                refund_registration(reg, reason=reason or "Event cancelled by staff.")
            except Exception as exc:  # pragma: no cover - refund failure should not block cancel
                logger.warning("Refund failed for registration %s during event cancel: %s", reg.pk, exc)
            else:
                if reg.status != "refunded":
                    cancel(reg, reason=reason or "Event cancelled.")

    return event


def duplicate_event(event: Event, actor=None) -> Event:
    """Duplicate an event as a draft (organizer or staff)."""
    new_event = Event(
        title=f"{event.title} (copy)",
        description=event.description,
        event_type=event.event_type,
        start_date=event.start_date,
        end_date=event.end_date,
        location=event.location,
        is_free=event.is_free,
        capacity=event.capacity,
        min_quantity=event.min_quantity,
        timezone=event.timezone,
        is_online=event.is_online,
        online_join_url=event.online_join_url,
        organizer=actor or event.organizer,
        status="draft",
    )
    new_event.save()
    return new_event


def promote_waitlist(
    event: Event, hold_minutes: int = WAITLIST_HOLD_MINUTES
) -> list[EventRegistration]:
    """Promote the earliest waitlisted registration(s) when a seat opens.

    Free registrations are confirmed immediately; paid ones move to pending
    with an explicit ``hold_expires_at`` deadline and a checkout email, so a
    promoted seat cannot be held forever without payment.
    """
    promoted: list[EventRegistration] = []

    for ticket in event.ticket_types.filter(is_active=True):
        remaining = ticket.seats_remaining
        if remaining is None or remaining <= 0:
            continue

        waitlisted = (
            EventRegistration.objects.filter(
                event=event, ticket=ticket, status="waitlisted"
            )
            .order_by("created_at")
        )

        for reg in waitlisted:
            if remaining is not None and remaining <= 0:
                break
            if reg.status != "waitlisted":
                continue
            if reg.total <= 0:
                reg.status = "confirmed"
                reg.confirmed_at = reg.confirmed_at or timezone.now()
                reg.hold_expires_at = None
                reg.save(
                    update_fields=[
                        "status",
                        "confirmed_at",
                        "hold_expires_at",
                        "updated_at",
                    ]
                )
            else:
                reg.status = "pending"
                reg.hold_expires_at = timezone.now() + timezone.timedelta(
                    minutes=hold_minutes
                )
                reg.save(
                    update_fields=["status", "hold_expires_at", "updated_at"]
                )
                send_waitlist_promotion_email(reg)
            promoted.append(reg)
            remaining -= 1

    return promoted


def expire_due_holds(event: Event, now=None) -> int:
    """Release paid pending registrations whose explicit hold has elapsed.

    Only rows with a ``hold_expires_at`` are considered, so a normal paid
    checkout (which has no hold) is never cancelled here. Releasing seats
    promotes the next person on the waitlist.
    """
    now = now or timezone.now()
    due = EventRegistration.objects.filter(
        event=event,
        status="pending",
        total__gt=0,
        hold_expires_at__lte=now,
    )
    count = 0
    for reg in due:
        cancel(reg, reason="Payment hold expired.")
        count += 1
    if count:
        promote_waitlist(event)
    return count


def expire_waitlist_holds(
    event: Event, hold_minutes: int = WAITLIST_HOLD_MINUTES
) -> int:
    """Expire due holds, including legacy pending rows without one.

    Rows created before ``hold_expires_at`` existed fall back to the older
    ``updated_at`` window so the first run after the migration still clears
    stale promotions. Returns the number of registrations released.
    """
    now = timezone.now()
    cutoff = now - timezone.timedelta(minutes=hold_minutes)
    legacy = EventRegistration.objects.filter(
        event=event,
        status="pending",
        total__gt=0,
        hold_expires_at__isnull=True,
        updated_at__lt=cutoff,
    )
    legacy_ids = list(legacy.values_list("pk", flat=True))
    for reg in EventRegistration.objects.filter(pk__in=legacy_ids):
        cancel(reg, reason="Payment hold expired.")

    count = len(legacy_ids) + expire_due_holds(event, now=now)
    if legacy_ids:
        promote_waitlist(event)
    return count


def increment_event_view(event: Event) -> None:
    """Increment the public detail-view counter for today."""
    today = timezone.now().date()
    metric, _created = EventDailyMetric.objects.get_or_create(event=event, date=today)
    EventDailyMetric.objects.filter(pk=metric.pk).update(views=F("views") + 1)


def increment_checkout_start(event: Event) -> None:
    """Increment the checkout-start counter for today."""
    today = timezone.now().date()
    metric, _created = EventDailyMetric.objects.get_or_create(event=event, date=today)
    EventDailyMetric.objects.filter(pk=metric.pk).update(checkout_starts=F("checkout_starts") + 1)


def record_registration(event: Event, amount: Decimal = Decimal("0.00")) -> None:
    """Increment registrations and revenue for today."""
    today = timezone.now().date()
    metric, _created = EventDailyMetric.objects.get_or_create(event=event, date=today)
    EventDailyMetric.objects.filter(pk=metric.pk).update(
        registrations=F("registrations") + 1,
        revenue=F("revenue") + amount,
    )


__all__ = [
    "EventLifecycleError",
    "submit_for_review",
    "approve_event",
    "reject_event",
    "publish_event",
    "unpublish_event",
    "cancel_event",
    "duplicate_event",
    "promote_waitlist",
    "expire_due_holds",
    "expire_waitlist_holds",
    "WAITLIST_HOLD_MINUTES",
    "increment_event_view",
    "increment_checkout_start",
    "record_registration",
]
