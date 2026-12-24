"""Registration creation, lookup and cancellation services."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from django.db import transaction
from django.utils import timezone

if TYPE_CHECKING:
    from ..models import EventRegistration, TicketType


def create_registration(
    *,
    event,
    user,
    ticket: "TicketType | None",
    quantity: int,
    contact_email: str = "",
) -> "EventRegistration":
    """Create a new registration with money snapshot.

    The caller is responsible for checking capacity and ticket availability
    before calling this function.
    """
    from ..models import EventRegistration, RegistrationAttendee

    if ticket:
        unit_price = ticket.price
        currency = ticket.currency
    else:
        unit_price = Decimal("0")
        currency = getattr(event, "currency", "USD") or "USD"

    total = unit_price * quantity

    with transaction.atomic():
        registration = EventRegistration.objects.create(
            event=event,
            user=user,
            ticket=ticket,
            quantity=quantity,
            unit_price=unit_price,
            total=total,
            currency=currency,
            contact_email=contact_email or user.email,
            status="pending" if total > 0 else "confirmed",
        )

        # Create attendee rows (one per seat)
        attendees = [
            RegistrationAttendee(
                registration=registration,
                first_name=user.first_name or "Attendee",
                last_name=user.last_name or "",
                email=user.email,
            )
            for _ in range(quantity)
        ]
        RegistrationAttendee.objects.bulk_create(attendees)

        # Log the creation
        _log_event_action(event, "created", actor=user, registration=registration)

    return registration


def get_user_registrations(user, *, event=None, status=None):
    """Return registrations for a user, optionally filtered by event/status."""
    from ..models import EventRegistration

    qs = EventRegistration.objects.select_related("event", "ticket").filter(user=user)
    if event:
        qs = qs.filter(event=event)
    if status:
        qs = qs.filter(status=status)
    return qs


def cancel_registration(
    registration: "EventRegistration",
    *,
    actor=None,
    reason: str = "",
) -> "EventRegistration":
    """Cancel a registration and release its seats.

    If the registration was paid, the caller should also call
    ``process_refund`` to handle the financial side.
    """
    from ..models import EventAuditLog

    if registration.status in ("cancelled", "refunded"):
        return registration  # already cancelled

    with transaction.atomic():
        registration.status = "cancelled"
        registration.cancelled_at = timezone.now()
        registration.failure_reason = reason
        registration.save(update_fields=["status", "cancelled_at", "failure_reason", "updated_at"])

        _log_event_action(
            registration.event,
            "cancelled",
            actor=actor,
            registration=registration,
            metadata={"reason": reason},
        )

    return registration


def _log_event_action(event, action: str, *, actor=None, registration=None, metadata=None):
    """Helper to create an audit log entry."""
    from ..models import EventAuditLog

    EventAuditLog.objects.create(
        event=event,
        registration=registration,
        action=action,
        actor=actor,
        metadata=metadata or {},
    )
