"""Event registration lifecycle services.

Everything that mutates registration state goes through this module so the
JSON API, the (optional) Django admin and the expiry command all apply the
same rules:

* capacity + per-ticket seats are checked before a seat is held;
* sold-out events waitlist instead of failing;
* money is snapshotted at registration time;
* refunds only ever credit what was actually paid;
* every lifecycle change writes an ``EventAuditLog`` row.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone

from apps.events.models import (
    ACTIVE_STATUSES,
    SEAT_HOLDING_STATUSES,
    EventAuditLog,
    EventDailyMetric,
    EventRegistration,
    RegistrationAttendee,
    TicketType,
)
from apps.events.payments import (
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
    PaymentHandle,
    create_payment,
    refund_payment,
)

logger = logging.getLogger(__name__)


class RegistrationError(Exception):
    """The registration cannot be created; ``code`` is the API error code."""

    def __init__(self, message: str, code: str = "registration_error"):
        super().__init__(message)
        self.message = message
        self.code = code


class RefundError(Exception):
    """The registration cannot be refunded/cancelled."""

    def __init__(self, message: str, code: str = "refund_error"):
        super().__init__(message)
        self.message = message
        self.code = code


@dataclass
class CheckoutResult:
    registration: EventRegistration
    payment: PaymentHandle | None = None


# ── Metrics ────────────────────────────────────────────────────────────────


def _bump_metric(event, **deltas) -> None:
    """Atomically add ``deltas`` to today's counters for one event.

    ``update_or_create(defaults={field: F(field) + 1})`` cannot work here:
    F() expressions are update-only, so a first write for the day would try to
    INSERT the expression. Create the row first with plain values, then bump.
    """
    today = timezone.localdate()
    EventDailyMetric.objects.get_or_create(event=event, date=today)
    EventDailyMetric.objects.filter(event=event, date=today).update(
        **{field: F(field) + value for field, value in deltas.items()}
    )


def increment_event_view(event) -> None:
    """Count a public detail-page view (best effort, never breaks the page)."""
    try:
        _bump_metric(event, views=1)
    except Exception:  # pragma: no cover - metrics are non-critical
        logger.exception("event view metric failed for %s", event.pk)


def increment_checkout_start(event) -> None:
    try:
        _bump_metric(event, checkout_starts=1)
    except Exception:  # pragma: no cover - metrics are non-critical
        logger.exception("event checkout metric failed for %s", event.pk)


def record_registration(event, *, revenue: Decimal = Decimal("0")) -> None:
    try:
        _bump_metric(event, registrations=1, revenue=Decimal(str(revenue or 0)))
    except Exception:  # pragma: no cover - metrics are non-critical
        logger.exception("event registration metric failed for %s", event.pk)


def event_analytics(event) -> dict:
    """Funnel totals + last 30 days for the organizer analytics panel."""
    rows = list(event.daily_metrics.order_by("-date")[:30])
    totals = {
        "views": sum(row.views for row in rows),
        "checkout_starts": sum(row.checkout_starts for row in rows),
        "registrations": sum(row.registrations for row in rows),
        "revenue": str(sum((row.revenue for row in rows), Decimal("0"))),
    }
    sold = (
        event.registrations.filter(status__in=SEAT_HOLDING_STATUSES).aggregate(
            total=Sum("quantity")
        )["total"]
        or 0
    )
    return {
        "slug": event.slug,
        "title": event.title,
        "capacity": event.capacity,
        "seats_sold": int(sold),
        "seats_remaining": event.seats_remaining,
        "confirmed": event.registrations.filter(status="confirmed").count(),
        "waitlisted": event.registrations.filter(status="waitlisted").count(),
        "cancelled": event.registrations.filter(status__in=["cancelled", "refunded"]).count(),
        "totals": totals,
        "daily": [
            {
                "date": row.date.isoformat(),
                "views": row.views,
                "checkout_starts": row.checkout_starts,
                "registrations": row.registrations,
                "revenue": str(row.revenue),
            }
            for row in rows
        ],
    }


# ── Registration ───────────────────────────────────────────────────────────


def active_registration_for(user, event):
    """The user's live registration for this event, if any."""
    if not user or not getattr(user, "is_authenticated", False):
        return None
    return (
        event.registrations.filter(user=user, status__in=ACTIVE_STATUSES)
        .order_by("-created_at")
        .first()
    )


def _resolve_ticket(event, ticket_id) -> TicketType | None:
    if ticket_id in (None, "", 0, "0"):
        return (
            event.ticket_types.filter(is_active=True).order_by("sort_order", "price").first()
        )
    try:
        return event.ticket_types.get(pk=ticket_id)
    except (TicketType.DoesNotExist, ValueError, TypeError):
        raise RegistrationError("Select a ticket type to continue.", "ticket_required")


@transaction.atomic
def register(
    *,
    user,
    event,
    ticket_id=None,
    quantity: int = 1,
    attendees: list[dict] | None = None,
    provider: str = "",
    return_url: str = "",
    cancel_url: str = "",
) -> CheckoutResult:
    """Create (or waitlist) a registration and start payment when needed."""
    if not getattr(user, "is_authenticated", False):
        raise RegistrationError("Sign in to register for this event.", "auth_required")
    if event.status != event.EventStatus.PUBLISHED:
        raise RegistrationError("This event is not open for registration.", "not_published")

    existing = active_registration_for(user, event)
    if existing is not None:
        raise RegistrationError(
            "You already hold a seat for this event.", "already_registered"
        )

    try:
        quantity = int(quantity or 1)
    except (TypeError, ValueError):
        raise RegistrationError("Choose how many seats you need.", "invalid_quantity")
    minimum = max(1, int(event.min_quantity or 1))
    if quantity < minimum:
        quantity = minimum
    if quantity > 20:
        raise RegistrationError(
            "That is more seats than this event allows in one booking.", "too_many"
        )

    ticket = _resolve_ticket(event, ticket_id)
    if ticket is not None:
        if not ticket.is_active:
            raise RegistrationError("That ticket is no longer available.", "ticket_required")
        if not ticket.sales_open:
            raise RegistrationError("Ticket sales are closed for this event.", "sales_closed")

    unit_price = Decimal(str(ticket.price)) if ticket is not None else Decimal("0")
    if event.is_free:
        unit_price = Decimal("0")
    total = unit_price * quantity
    currency = (ticket.currency if ticket is not None else "") or getattr(
        settings, "EVENTS_CURRENCY", "EUR"
    )

    # ── Capacity ──────────────────────────────────────────────────────
    remaining_event = event.seats_remaining
    remaining_ticket = ticket.seats_remaining if ticket is not None else None
    sold_out = (
        (remaining_event is not None and remaining_event < quantity)
        or (remaining_ticket is not None and remaining_ticket < quantity)
    )

    status = "waitlisted" if sold_out else ("pending" if total > 0 else "confirmed")
    registration = EventRegistration.objects.create(
        event=event,
        user=user,
        ticket=ticket,
        quantity=quantity,
        unit_price=unit_price,
        total=total,
        currency=currency,
        status=status,
        contact_email=getattr(user, "email", "") or "",
        confirmed_at=timezone.now() if status == "confirmed" else None,
    )

    # One attendee row per seat; the account holder fills the first seat.
    supplied = [row for row in (attendees or []) if isinstance(row, dict)]
    holder_name = (getattr(user, "get_full_name", lambda: "")() or "").strip()
    first, _, last = holder_name.partition(" ")
    rows = [
        {
            "first_name": (supplied[0].get("first_name") if supplied else "") or first or getattr(user, "username", "Guest"),
            "last_name": (supplied[0].get("last_name") if supplied else "") or last,
            "email": (supplied[0].get("email") if supplied else "") or getattr(user, "email", ""),
        }
    ]
    for index in range(1, quantity):
        row = supplied[index] if index < len(supplied) else {}
        rows.append(
            {
                "first_name": str(row.get("first_name", "") or ""),
                "last_name": str(row.get("last_name", "") or ""),
                "email": str(row.get("email", "") or ""),
            }
        )
    RegistrationAttendee.objects.bulk_create(
        [
            RegistrationAttendee(
                registration=registration,
                first_name=str(row["first_name"])[:100],
                last_name=str(row["last_name"])[:100],
                email=str(row["email"])[:254],
            )
            for row in rows
        ]
    )

    EventAuditLog.objects.create(
        event=event,
        registration=registration,
        action=EventAuditLog.Action.CREATED,
        actor=user if getattr(user, "is_staff", False) else None,
        note=f"Registered {quantity} seat(s) ({status}).",
        metadata={"quantity": quantity, "total": str(total)},
    )
    record_registration(event, revenue=total if status == "confirmed" else Decimal("0"))

    if status != "pending":
        return CheckoutResult(registration=registration, payment=None)

    # ── Payment ───────────────────────────────────────────────────────
    reference = f"eventreg-{registration.pk}"
    try:
        handle = create_payment(
            provider=provider,
            amount=total,
            currency=currency,
            reference=reference,
            email=registration.contact_email,
            description=f"{event.title} — {quantity} seat(s)",
            return_url=return_url,
            cancel_url=cancel_url,
        )
    except PaymentGatewayNotConfigured as exc:
        registration.status = "cancelled"
        registration.failure_reason = str(exc)
        registration.cancelled_at = timezone.now()
        registration.save(update_fields=["status", "failure_reason", "cancelled_at", "updated_at"])
        raise RegistrationError(
            "Payments are not configured yet. Please try again later.", "not_configured"
        ) from exc
    except PaymentGatewayError as exc:
        registration.status = "cancelled"
        registration.failure_reason = str(exc)
        registration.cancelled_at = timezone.now()
        registration.save(update_fields=["status", "failure_reason", "cancelled_at", "updated_at"])
        raise RegistrationError(
            "We could not start the payment. Please try again.", "provider_error"
        ) from exc

    registration.payment_provider = handle.provider
    registration.payment_reference = handle.reference
    if handle.status == "captured":
        # Mock gateway: treat the charge as completed right away.
        registration.status = "confirmed"
        registration.confirmed_at = timezone.now()
        record_registration(event, revenue=total)
    registration.save(
        update_fields=[
            "payment_provider",
            "payment_reference",
            "status",
            "confirmed_at",
            "updated_at",
        ]
    )
    return CheckoutResult(registration=registration, payment=handle)


def confirm_registration(registration: EventRegistration, reference: str = "") -> EventRegistration:
    """Mark a pending registration as paid/confirmed (return or webhook road)."""
    if registration.status == "confirmed":
        return registration
    registration.status = "confirmed"
    registration.confirmed_at = timezone.now()
    if reference:
        registration.payment_reference = reference
    registration.save(update_fields=["status", "confirmed_at", "payment_reference", "updated_at"])
    record_registration(registration.event, revenue=registration.total)
    EventAuditLog.objects.create(
        event=registration.event,
        registration=registration,
        action=EventAuditLog.Action.EDITED,
        note="Payment confirmed.",
    )
    return registration


# ── Cancel / refund ────────────────────────────────────────────────────────


@transaction.atomic
def cancel(*, registration: EventRegistration, refund: bool = True, actor=None) -> dict:
    """Cancel a registration, refunding through the provider when paid."""
    if registration.status in {"cancelled", "refunded"}:
        raise RefundError("This registration is already cancelled.", "already_cancelled")

    refund_payload = None
    amount_paid = Decimal(str(registration.total or 0))
    if refund and amount_paid > 0 and registration.status == "confirmed":
        try:
            refund_payload = refund_payment(
                provider=registration.payment_provider or "mock",
                reference=registration.payment_reference,
                amount=amount_paid,
                currency=registration.currency,
            )
        except PaymentGatewayNotConfigured as exc:
            raise RefundError(
                "Refunds are not configured for this payment method. Contact the organizer.",
                "not_configured",
            ) from exc
        except PaymentGatewayError as exc:
            raise RefundError(
                "The refund could not be processed. Please try again.", "provider_error"
            ) from exc

    registration.status = "refunded" if refund_payload else "cancelled"
    registration.cancelled_at = timezone.now()
    registration.failure_reason = "Cancelled by participant." if actor is None else "Cancelled by staff."
    if refund_payload:
        registration.refunded_amount = amount_paid
    registration.save(
        update_fields=[
            "status",
            "cancelled_at",
            "failure_reason",
            "refunded_amount",
            "updated_at",
        ]
    )

    EventAuditLog.objects.create(
        event=registration.event,
        registration=registration,
        actor=actor,
        action=EventAuditLog.Action.REFUND if refund_payload else EventAuditLog.Action.CANCELLED,
        note="Registration cancelled." + (" Refund issued." if refund_payload else ""),
        metadata=refund_payload or {},
    )

    # Free a waitlisted seat when one opens up.
    _promote_waitlist(registration.event)
    return {"registration": registration, "refund": refund_payload}


def _promote_waitlist(event) -> None:
    """Promote the oldest waitlisted row when seats are available again."""
    remaining = event.seats_remaining
    if remaining is None or remaining <= 0:
        return
    candidate = (
        event.registrations.filter(status="waitlisted").order_by("created_at").first()
    )
    if candidate is None:
        return
    candidate.status = "pending" if candidate.total > 0 else "confirmed"
    if candidate.status == "confirmed":
        candidate.confirmed_at = timezone.now()
    candidate.hold_expires_at = timezone.now() + timedelta(hours=48)
    candidate.save(update_fields=["status", "confirmed_at", "hold_expires_at", "updated_at"])
    EventAuditLog.objects.create(
        event=event,
        registration=candidate,
        action=EventAuditLog.Action.EDITED,
        note="Promoted from the waiting list.",
    )


def expire_holds(now=None) -> int:
    """Cancel promoted waitlist seats whose payment window has passed."""
    now = now or timezone.now()
    expired = EventRegistration.objects.filter(
        status="pending", hold_expires_at__lt=now
    )
    count = 0
    for registration in expired:
        registration.status = "cancelled"
        registration.cancelled_at = now
        registration.failure_reason = "Seat hold expired."
        registration.save(update_fields=["status", "cancelled_at", "failure_reason", "updated_at"])
        _promote_waitlist(registration.event)
        count += 1
    return count


# ── Attendee check-in ──────────────────────────────────────────────────────


def check_in(*, registration: EventRegistration, attendee_id=None, actor=None) -> list[RegistrationAttendee]:
    """Check in one attendee row (or every row on the registration)."""
    rows = registration.attendees.all()
    if attendee_id is not None:
        rows = rows.filter(pk=attendee_id)
    rows = list(rows)
    if not rows:
        raise RefundError("That attendee is not part of this registration.", "not_found")
    now = timezone.now()
    for row in rows:
        if row.checked_in_at is None:
            row.checked_in_at = now
            row.checked_in_by = actor if getattr(actor, "is_authenticated", False) else None
            row.save(update_fields=["checked_in_at", "checked_in_by"])
    EventAuditLog.objects.create(
        event=registration.event,
        registration=registration,
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        action=EventAuditLog.Action.CHECK_IN,
        note=f"Checked in {len(rows)} attendee(s).",
    )
    return rows


# ── Serialisation helpers shared by the API ────────────────────────────────


def serialize_ticket(ticket: TicketType) -> dict:
    return {
        "id": int(ticket.pk),
        "name": ticket.name,
        "description": ticket.description,
        "price": str(ticket.price),
        "currency": ticket.currency,
        "capacity": ticket.capacity,
        "seats_remaining": ticket.seats_remaining,
        "is_free": ticket.is_free,
        "sales_open": ticket.sales_open,
    }


def serialize_attendee(attendee: RegistrationAttendee) -> dict:
    return {
        "id": attendee.pk,
        "first_name": attendee.first_name,
        "last_name": attendee.last_name,
        "email": attendee.email,
        "role": attendee.role,
        "checked_in_at": attendee.checked_in_at.isoformat() if attendee.checked_in_at else None,
        "checked_in_by": attendee.checked_in_by_id,
    }


def serialize_registration(registration: EventRegistration) -> dict:
    event = registration.event
    return {
        "id": registration.pk,
        "status": registration.status,
        "event": str(event.pk),
        "event_slug": event.slug,
        "event_title": event.title,
        "event_start": event.start_date.isoformat() if event.start_date else None,
        "event_end": event.end_date.isoformat() if event.end_date else None,
        "event_location": event.location,
        "ticket": registration.ticket.name if registration.ticket else None,
        "quantity": registration.quantity,
        "unit_price": str(registration.unit_price),
        "total": str(registration.total),
        "currency": registration.currency,
        "contact_email": registration.contact_email,
        "created_at": registration.created_at.isoformat(),
        "confirmed_at": registration.confirmed_at.isoformat() if registration.confirmed_at else None,
        "attendees": [serialize_attendee(row) for row in registration.attendees.all()],
    }


def today() -> date:
    return timezone.localdate()
