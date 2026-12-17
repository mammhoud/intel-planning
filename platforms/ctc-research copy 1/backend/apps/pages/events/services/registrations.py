"""Registration rules — the only place allowed to decide who gets a seat.

Kept free of HTTP concerns so checkout, the admin, and the webhook receiver
all apply exactly the same rules:

* **Price is computed here, server-side**, from the ticket row. A client can
  send any amount it likes; checkout never reads it.
* **A seat is held by ``pending`` and ``confirmed``** registrations, so an
  unpaid checkout does not let the last seat be sold twice.
* **Confirmation is idempotent** — webhooks replay, so ``confirm()`` on an
  already-confirmed registration does nothing (and never re-sends mail).
"""

from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping, Sequence
from decimal import Decimal, InvalidOperation
from typing import Any

from django.contrib.auth import get_user_model
from django.db import transaction as db_transaction
from django.utils import timezone

from ..models import (
    ACTIVE_STATUSES,
    SEAT_HOLDING_STATUSES,
    EventRegistration,
    RegistrationAttendee,
    TicketType,
)

logger = logging.getLogger(__name__)

#: Checkout accepts at most this many seats per registration.
MAX_QUANTITY = 10

CANCELLED_STATUSES = {"cancelled", "refunded"}


class RegistrationError(Exception):
    """A rule rejected the registration. ``code`` is the machine-readable form."""

    def __init__(self, message: str, code: str = "invalid"):
        super().__init__(message)
        self.code = code
        self.message = message


# ── Reading ────────────────────────────────────────────────────────────
def registrations_for(user) -> tuple[list[EventRegistration], list[EventRegistration]]:
    """The user's own registrations, split into upcoming and past."""
    if user is None or not user.is_authenticated:
        return [], []
    rows = (
        EventRegistration.objects.filter(user=user)
        .select_related("event", "ticket")
        .prefetch_related("attendees")
    )
    now = timezone.now()
    upcoming: list[EventRegistration] = []
    past: list[EventRegistration] = []
    for reg in rows:
        end = reg.event.end_date or reg.event.start_date
        if reg.status in CANCELLED_STATUSES:
            past.append(reg)
        elif end is None or end >= now:
            # An undated event has not happened yet, so it stays upcoming.
            upcoming.append(reg)
        else:
            past.append(reg)
    return upcoming, past


def active_registration_for(user, event) -> EventRegistration | None:
    """The user's live registration for an event, if any."""
    if user is None or not user.is_authenticated:
        return None
    return (
        EventRegistration.objects.filter(
            user=user, event=event, status__in=ACTIVE_STATUSES
        )
        .order_by("-created_at")
        .first()
    )


def seats_remaining(ticket: TicketType | None) -> int | None:
    """Remaining seats on a ticket (``None`` = unlimited), free entry = huge."""
    if ticket is None:
        return None
    return ticket.seats_remaining


# ── Writing ────────────────────────────────────────────────────────────
def price_for(ticket: TicketType | None, quantity: int) -> tuple[Decimal, Decimal, str]:
    """Server-side price for a quantity. Returns ``(unit, total, currency)``."""
    if type(quantity) is not int or quantity < 1 or quantity > MAX_QUANTITY:
        raise RegistrationError(
            f"Quantity must be between 1 and {MAX_QUANTITY}.", code="invalid_quantity"
        )
    if ticket is None:
        return Decimal("0.00"), Decimal("0.00"), "USD"
    try:
        unit = Decimal(str(ticket.price))
    except (InvalidOperation, TypeError) as exc:  # pragma: no cover - model validated
        raise RegistrationError("Ticket price is invalid.", code="invalid_price") from exc
    return unit, (unit * quantity), (ticket.currency or "USD").upper()


def register(
    *,
    user,
    event,
    ticket: TicketType | None = None,
    quantity: int = 1,
    attendees: Sequence[Mapping[str, Any]] | None = None,
    contact_email: str = "",
) -> EventRegistration:
    """Create a registration for *user* under the capacity and sales rules.

    Raises :class:`RegistrationError` with a stable ``code`` the API maps to
    an HTTP 400. Free registrations come back ``confirmed``; paid ones are
    ``pending`` until the payment (or its webhook) lands; sold-out tickets
    come back ``waitlisted`` without charging anything.
    """
    if user is None or not user.is_authenticated:
        raise RegistrationError("Sign in to register.", code="auth_required")
    if not getattr(event, "is_active", False) or not getattr(event, "is_visible", False):
        raise RegistrationError("This event is not open for registration.", code="event_closed")

    # Double-registration guard: one live registration per person per event.
    if active_registration_for(user, event) is not None:
        raise RegistrationError(
            "You are already registered for this event.", code="already_registered"
        )

    if ticket is not None:
        if ticket.event_id != event.pk or not ticket.is_active:
            raise RegistrationError("That ticket is not on sale.", code="ticket_unavailable")
        if not ticket.sales_open:
            raise RegistrationError(
                "Sales for this ticket are closed right now.", code="sales_closed"
            )

    unit, total, currency = price_for(ticket, quantity)

    # Capacity: a seat is held by pending + confirmed rows. Full (or not
    # enough seats left for this order) → waitlist instead of overselling.
    waitlisted = False
    if ticket is not None:
        remaining = ticket.seats_remaining
        if remaining is not None and remaining < quantity:
            waitlisted = True

    status = "waitlisted" if waitlisted else "pending"

    # The row and its attendees are written atomically; confirmation mail is
    # sent afterwards (see finalize_free) so no email escapes a rollback.
    with db_transaction.atomic():
        registration = EventRegistration.objects.create(
            event=event,
            user=user,
            ticket=ticket,
            quantity=quantity,
            unit_price=unit,
            total=total,
            currency=currency,
            status=status,
            contact_email=(contact_email or getattr(user, "email", "") or "").strip(),
        )
        _create_attendees(registration, attendees)

    return finalize_free(registration)


def finalize_free(registration: EventRegistration) -> EventRegistration:
    """Confirm a free (or waitlist-free) registration after the row exists.

    Called outside the creation transaction so the confirmation mail is only
    sent once the write is durable.
    """
    if registration.status == "pending" and registration.total <= 0:
        return confirm(registration)
    return registration


def _create_attendees(
    registration: EventRegistration, attendees: Iterable[Mapping[str, Any]] | None
) -> None:
    """Materialise attendee rows; fall back to the account holder."""
    rows = [a for a in (attendees or []) if isinstance(a, Mapping)]
    if not rows:
        user = registration.user
        first = getattr(user, "first_name", "") or getattr(user, "username", "Guest")
        RegistrationAttendee.objects.create(
            registration=registration,
            first_name=first,
            last_name=getattr(user, "last_name", "") or "",
            email=registration.contact_email or getattr(user, "email", ""),
        )
        return
    # Never create more attendee rows than seats bought.
    for data in rows[: registration.quantity]:
        RegistrationAttendee.objects.create(
            registration=registration,
            first_name=str(data.get("first_name", "")).strip()[:100] or "Guest",
            last_name=str(data.get("last_name", "")).strip()[:100],
            email=str(data.get("email", "")).strip()[:254],
            role=str(data.get("role", "")).strip()[:100],
            dietary_needs=str(data.get("dietary_needs", "")).strip(),
            access_needs=str(data.get("access_needs", "")).strip(),
        )


def confirm(registration: EventRegistration, *, payment=None) -> EventRegistration:
    """Confirm a registration. Idempotent; safe to call from a replayed webhook.

    ``payment`` is the completed ``PaymentTransaction`` (when the confirmation
    came from a webhook); it is only used for logging context.
    """
    if registration.status == "confirmed":
        return registration
    if registration.status in CANCELLED_STATUSES:
        logger.warning(
            "Ignoring confirm for %s: registration is %s.",
            registration.pk,
            registration.status,
        )
        return registration

    registration.status = "confirmed"
    registration.confirmed_at = registration.confirmed_at or timezone.now()
    # Payment landed, so any waitlist hold on this seat is satisfied.
    registration.hold_expires_at = None
    registration.save(
        update_fields=["status", "confirmed_at", "hold_expires_at", "updated_at"]
    )
    logger.info(
        "Registration %s confirmed%s.",
        registration.pk,
        f" via {payment.provider} {payment.reference}" if payment is not None else "",
    )

    send_confirmation_email(registration)
    return registration


def cancel(registration: EventRegistration, reason: str = "") -> EventRegistration:
    """Cancel a registration and release its seats. Idempotent."""
    if registration.status in CANCELLED_STATUSES:
        return registration
    registration.status = "cancelled"
    registration.cancelled_at = timezone.now()
    registration.failure_reason = reason or "Cancelled."
    registration.save(
        update_fields=["status", "cancelled_at", "failure_reason", "updated_at"]
    )
    logger.info("Registration %s cancelled.", registration.pk)
    return registration


def mark_refunded(registration: EventRegistration) -> EventRegistration:
    """Flip a registration to refunded after the money went back."""
    if registration.status == "refunded":
        return registration
    registration.status = "refunded"
    registration.cancelled_at = registration.cancelled_at or timezone.now()
    registration.save(update_fields=["status", "cancelled_at", "updated_at"])
    return registration


def release_if_unpaid(registration: EventRegistration, reason: str = "") -> EventRegistration:
    """Free the seat when a payment attempt failed. Only pending ones move."""
    if registration.status != "pending":
        return registration
    return cancel(registration, reason=reason or "Payment failed.")


# ── Mail ───────────────────────────────────────────────────────────────
def send_confirmation_email(registration: EventRegistration) -> bool:
    """Send the confirmation through the shared email service.

    A mail problem never rolls back a confirmation the provider already
    paid for — it is logged and the receipt can be re-sent later.
    """
    recipient = registration.contact_email or getattr(registration.user, "email", "")
    if not recipient:
        logger.warning("Registration %s has no contact email; skipping mail.", registration.pk)
        return False
    try:
        from apps.domain.services.email.email_service import EmailService

        EmailService().send_invitation(
            recipient=recipient,
            template_name="emails/event_registration_confirmation.html",
            context={
                "subject": f"Registration confirmed — {registration.event.title}",
                "registration": registration,
                "event": registration.event,
                "user": registration.user,
            },
            queue=False,
        )
        return True
    except Exception:  # noqa: BLE001 - mail must never undo a confirmation
        logger.exception(
            "Could not send confirmation for registration %s.", registration.pk
        )
        return False


def send_waitlist_promotion_email(registration: EventRegistration) -> bool:
    """Tell a promoted participant that a seat opened and when it expires.

    Like the confirmation mail, a delivery problem is logged and never
    rolls back the promotion.
    """
    recipient = registration.contact_email or getattr(registration.user, "email", "")
    if not recipient:
        logger.warning(
            "Registration %s has no contact email; skipping promotion mail.",
            registration.pk,
        )
        return False
    try:
        from apps.domain.services.email.email_service import EmailService

        EmailService().send_invitation(
            recipient=recipient,
            template_name="emails/event_waitlist_promotion.html",
            context={
                "subject": f"A seat opened — {registration.event.title}",
                "registration": registration,
                "event": registration.event,
                "user": registration.user,
                "hold_expires_at": registration.hold_expires_at,
            },
            queue=False,
        )
        return True
    except Exception:  # noqa: BLE001 - mail must never undo a promotion
        logger.exception(
            "Could not send waitlist promotion for registration %s.", registration.pk
        )
        return False


__all__ = [
    "MAX_QUANTITY",
    "RegistrationError",
    "active_registration_for",
    "cancel",
    "confirm",
    "finalize_free",
    "mark_refunded",
    "price_for",
    "register",
    "registrations_for",
    "release_if_unpaid",
    "seats_remaining",
    "send_confirmation_email",
    "send_waitlist_promotion_email",
]
