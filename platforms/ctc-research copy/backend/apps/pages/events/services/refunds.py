"""Refunding a paid event registration.

Policy lives here rather than in the view so every caller (API, profile panel,
admin action) applies the same rules:

* **Free or unpaid registrations just cancel** — there is nothing to refund.
* **Paid registrations refund through the original provider**, against the
  capture/intent that actually collected the money.
* **Refunds close when the event starts.** After that the registration can
  still be cancelled by staff, but not refunded by the participant.
* **Every step is idempotent** — a repeated request returns the existing
  refund instead of paying the participant twice.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from decimal import Decimal

from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

from apps.payments.gateways import PaymentGatewayError, get_gateway
from apps.payments.models import PaymentRefund, PaymentTransaction
from apps.payments.services import record_refund

from ..models import EventRegistration
from .registrations import cancel

logger = logging.getLogger(__name__)


class RefundError(Exception):
    """A refund could not be issued. ``code`` is the machine-readable form."""

    def __init__(self, message: str, code: str = "refund_failed"):
        super().__init__(message)
        self.message = message
        self.code = code


@dataclass(frozen=True)
class RefundResult:
    """What the caller tells the participant."""

    registration: EventRegistration
    provider: str = ""
    refund_id: str = ""
    amount: Decimal = Decimal("0.00")


def completed_transaction(registration: EventRegistration) -> PaymentTransaction | None:
    """The collected payment for a registration, if any.

    Includes already-refunded payments so a repeated request can report the
    refund it issued the first time instead of looking like a free order.
    """
    content_type = ContentType.objects.get_for_model(EventRegistration)
    return (
        PaymentTransaction.objects.filter(
            content_type=content_type,
            object_id=str(registration.pk),
            status__in=("completed", "refunded"),
        )
        .order_by("-completed_at")
        .first()
    )


def _existing_refund(transaction: PaymentTransaction) -> PaymentRefund | None:
    return transaction.refunds.filter(status="completed").order_by("-created_at").first()


def refund_registration(
    registration: EventRegistration,
    *,
    reason: str = "",
) -> RefundResult:
    """Cancel a registration and refund its payment when one exists.

    Raises:
        RefundError: the refund window is closed, or the provider refused.
    """
    if registration.status == "refunded":
        transaction = completed_transaction(registration)
        refund = _existing_refund(transaction) if transaction is not None else None
        return RefundResult(
            registration=registration,
            provider=transaction.provider if transaction is not None else "",
            refund_id=refund.refund_id if refund is not None else "",
            amount=refund.amount if refund is not None else Decimal("0.00"),
        )

    event_start = registration.event.start_date
    if event_start and event_start <= timezone.now():
        raise RefundError(
            "This event has already started, so the refund window is closed.",
            code="refund_window_closed",
        )

    transaction = completed_transaction(registration)
    if transaction is None:
        # Nothing was collected: cancelling is the whole operation.
        cancel(registration, reason=reason or "Cancelled by the participant.")
        return RefundResult(registration=registration)

    amount = transaction.amount - transaction.amount_refunded
    if amount <= 0:
        cancel(registration, reason=reason or "Cancelled by the participant.")
        return RefundResult(registration=registration, provider=transaction.provider)

    gateway = get_gateway(transaction.provider)
    # PayPal refunds are issued against the capture, Stripe against the intent.
    provider_id = str(
        (transaction.metadata or {}).get("capture_id") or transaction.transaction_id or ""
    )
    if not provider_id:
        raise RefundError(
            "The original payment has no provider identifier; refund it from the provider dashboard.",
            code="refund_unsupported",
        )

    try:
        provider_refund = gateway.refund_payment(
            provider_id, amount=amount, currency=transaction.currency
        )
    except PaymentGatewayError as exc:
        logger.warning("Refund failed for payment %s: %s", transaction.reference, exc)
        raise RefundError(
            "The payment provider could not refund this payment. Please try again.",
            code="refund_failed",
        ) from exc

    refund_id = str((provider_refund or {}).get("id") or f"{transaction.reference}:{amount}")
    # Release the seat first; recording the refund then emits
    # ``payment_refunded``, whose receiver flips the registration to refunded.
    cancel(registration, reason=reason or "Cancelled and refunded by the participant.")
    record_refund(
        transaction,
        refund_id=refund_id,
        amount=amount,
        status="completed",
        reason=reason or "Cancelled by the participant.",
        metadata={"source": "participant"},
    )
    registration.refresh_from_db()

    return RefundResult(
        registration=registration,
        provider=transaction.provider,
        refund_id=refund_id,
        amount=amount,
    )


__all__ = [
    "RefundError",
    "RefundResult",
    "completed_transaction",
    "refund_registration",
]
