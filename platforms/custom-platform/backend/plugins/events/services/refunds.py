"""Refund calculation and processing."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..models import EventRegistration


def calculate_refund_amount(registration: "EventRegistration") -> Decimal:
    """Calculate the refundable amount for a registration.

    Returns the total paid amount. Partial refunds based on policy
    can be implemented by multiplying with a factor.
    """
    if registration.total <= 0:
        return Decimal("0")

    # Check if there's a completed payment
    payment = registration.completed_payment
    if payment:
        return payment.amount

    return registration.total


def process_refund(
    registration: "EventRegistration",
    *,
    actor=None,
    reason: str = "",
    amount: Decimal | None = None,
) -> bool:
    """Process a refund for a registration.

    Returns True if the refund was initiated successfully.
    """
    from ..models import EventAuditLog

    if registration.status == "refunded":
        return False  # already refunded

    if registration.total <= 0:
        # Free event - just cancel
        from .registrations import cancel_registration
        cancel_registration(registration, actor=actor, reason=reason)
        return True

    refund_amount = amount or calculate_refund_amount(registration)

    if refund_amount <= 0:
        return False

    # The actual payment refund is handled by the payments app
    # via a webhook or async task. Here we just mark the registration
    # and create the audit log.
    registration.status = "refunded"
    registration.failure_reason = reason
    registration.save(update_fields=["status", "failure_reason", "updated_at"])

    EventAuditLog.objects.create(
        event=registration.event,
        registration=registration,
        action="refund",
        actor=actor,
        metadata={"amount": str(refund_amount), "reason": reason},
    )

    return True
