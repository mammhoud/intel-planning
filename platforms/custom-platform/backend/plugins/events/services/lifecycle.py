"""Event lifecycle actions: publish, cancel, duplicate."""

from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import transaction
from django.utils import timezone

if TYPE_CHECKING:
    from apps.domain.handlers.models.manage_event import Event


def publish_event(event: "Event", *, actor=None) -> "Event":
    """Publish an event (make it visible)."""
    from ..models import EventAuditLog

    if event.is_visible:
        return event

    with transaction.atomic():
        event.is_visible = True
        event.save(update_fields=["is_visible", "updated_at"])

        EventAuditLog.objects.create(
            event=event,
            action="published",
            actor=actor,
        )

    return event


def cancel_event(event: "Event", *, actor=None, reason: str = "") -> "Event":
    """Cancel an event (make it invisible)."""
    from ..models import EventAuditLog, EventRegistration

    if not event.is_visible:
        return event

    with transaction.atomic():
        # Cancel all pending/confirmed registrations
        EventRegistration.objects.filter(
            event=event,
            status__in=("pending", "confirmed", "waitlisted"),
        ).update(
            status="cancelled",
            cancelled_at=timezone.now(),
            failure_reason=reason or "Event cancelled by organizer",
        )

        event.is_visible = False
        event.save(update_fields=["is_visible", "updated_at"])

        EventAuditLog.objects.create(
            event=event,
            action="cancelled",
            actor=actor,
            metadata={"reason": reason},
        )

    return event


def duplicate_event(event: "Event", *, actor=None) -> "Event":
    """Create a duplicate of an event (as draft)."""
    from ..models import EventAuditLog, TicketType

    with transaction.atomic():
        # Create the new event
        new_event = Event.objects.create(
            title=f"{event.title} (Copy)",
            description=event.description,
            event_type=event.event_type,
            start_date=None,  # Require new dates
            end_date=None,
            location=event.location,
            content=event.content,
            is_visible=False,
            is_active=True,
            tags=event.tags.all(),
        )

        # Copy ticket types
        for ticket in event.ticket_types.all():
            TicketType.objects.create(
                event=new_event,
                name=ticket.name,
                description=ticket.description,
                price=ticket.price,
                currency=ticket.currency,
                capacity=ticket.capacity,
                sales_start=None,  # Reset sales window
                sales_end=None,
                is_active=False,  # Start inactive
                sort_order=ticket.sort_order,
            )

        EventAuditLog.objects.create(
            event=new_event,
            action="duplicated",
            actor=actor,
            metadata={"source_event": str(event.pk)},
        )

    return new_event
