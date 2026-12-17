"""Ledger writes.

Every state change goes through here so that two things stay true:

* **The ledger row exists before the provider is called.** If the provider
  request times out we still have a pending transaction carrying the reference,
  which is exactly what support needs to reconcile.
* **Signals fire once per real transition.** Replaying a webhook (providers
  retry) must not re-confirm a purchase, so a transaction that is already
  ``completed`` is left untouched and emits nothing.
"""

from __future__ import annotations

import logging
from decimal import Decimal
from typing import Any, Mapping

from django.contrib.contenttypes.models import ContentType
from django.db import transaction as db_transaction
from django.utils import timezone

from ..gateways import PaymentIntent, get_gateway
from ..models import PaymentRefund, PaymentTransaction
from ..signals import payment_failed, payment_refunded, payment_succeeded

logger = logging.getLogger(__name__)


def _target_fields(target: Any | None) -> dict[str, Any]:
    """Map an optional payable object onto the ledger's generic relation."""
    if target is None:
        return {"content_type": None, "object_id": ""}
    return {
        "content_type": ContentType.objects.get_for_model(target),
        "object_id": str(target.pk),
    }


def start_transaction(
    *,
    provider: str,
    amount: Decimal | str,
    currency: str,
    target: Any | None = None,
    metadata: Mapping[str, Any] | None = None,
    return_url: str = "",
    cancel_url: str = "",
) -> tuple[PaymentTransaction, PaymentIntent]:
    """Record a pending transaction and open the payment with the provider.

    Returns the ledger row and what the browser needs to complete the payment.
    Raises :class:`~apps.payments.gateways.PaymentGatewayNotConfigured` *before*
    writing anything when the provider has no credentials.

    ``return_url``/``cancel_url`` are where a redirect-based provider (PayPal)
    sends the browser afterwards; Stripe ignores them.
    """
    # Resolve the gateway first: a misconfigured provider must not leave a
    # pending transaction behind on every page load.
    gateway = get_gateway(provider)

    transaction = PaymentTransaction.objects.create(
        provider=gateway.provider,
        amount=Decimal(str(amount)),
        currency=currency.upper(),
        status="pending",
        metadata=dict(metadata or {}),
        **_target_fields(target),
    )

    intent = gateway.create_payment(
        amount=transaction.amount,
        currency=transaction.currency,
        reference=transaction.reference,
        return_url=return_url,
        cancel_url=cancel_url,
        metadata={"reference": transaction.reference},
    )

    # The client secret is safe for the browser but of no use to us later;
    # keep the rest of the provider payload for support and reconciliation.
    intent_payload = {k: v for k, v in dict(intent.raw).items() if k != "client_secret"}
    transaction.transaction_id = intent.provider_id or None
    transaction.metadata = {
        **transaction.metadata,
        "intent": intent_payload,
        "approval_url": intent.approval_url,
    }
    transaction.save(update_fields=["transaction_id", "metadata", "updated_at"])
    return transaction, intent


def find_transaction(
    *,
    provider: str,
    provider_id: str = "",
    reference: str = "",
) -> PaymentTransaction | None:
    """Locate a transaction by provider id, falling back to our reference."""
    if provider_id:
        found = PaymentTransaction.objects.filter(
            provider=provider, transaction_id=provider_id
        ).first()
        if found is not None:
            return found
    if reference:
        return PaymentTransaction.objects.filter(reference=reference).first()
    return None


@db_transaction.atomic
def mark_completed(
    transaction: PaymentTransaction,
    *,
    provider_id: str = "",
    payment_method: str = "",
    webhook_verified: bool = False,
    metadata: Mapping[str, Any] | None = None,
) -> PaymentTransaction:
    """Mark a transaction as collected. Idempotent."""
    if transaction.status == "completed":
        # A replayed webhook — record what we learned but do not re-fire.
        return transaction

    if provider_id:
        transaction.transaction_id = provider_id
    if payment_method:
        transaction.payment_method = payment_method
    if metadata:
        transaction.metadata = {**transaction.metadata, **dict(metadata)}
    transaction.status = "completed"
    transaction.webhook_verified = webhook_verified or transaction.webhook_verified
    transaction.failure_reason = ""
    transaction.completed_at = timezone.now()
    transaction.save(
        update_fields=[
            "transaction_id", "payment_method", "metadata", "status",
            "webhook_verified", "failure_reason", "completed_at", "updated_at",
        ]
    )

    logger.info("Payment %s completed via %s.", transaction.reference, transaction.provider)
    payment_succeeded.send(sender=PaymentTransaction, transaction=transaction)
    return transaction


def mark_failed(
    transaction: PaymentTransaction,
    reason: str = "",
    *,
    webhook_verified: bool = False,
) -> PaymentTransaction:
    """Mark a transaction as failed. Idempotent; a collected payment is never demoted."""
    if transaction.status in {"completed", "refunded"}:
        return transaction

    transaction.status = "failed"
    transaction.failure_reason = reason or transaction.failure_reason
    transaction.webhook_verified = webhook_verified or transaction.webhook_verified
    transaction.save(
        update_fields=["status", "failure_reason", "webhook_verified", "updated_at"]
    )
    logger.info("Payment %s failed: %s", transaction.reference, reason)
    payment_failed.send(sender=PaymentTransaction, transaction=transaction, reason=reason)
    return transaction


def mark_cancelled(transaction: PaymentTransaction, reason: str = "") -> PaymentTransaction:
    """Mark a transaction the buyer abandoned. Idempotent."""
    if transaction.status in {"completed", "refunded", "cancelled"}:
        return transaction

    transaction.status = "cancelled"
    transaction.failure_reason = reason or "Cancelled by the customer."
    transaction.save(update_fields=["status", "failure_reason", "updated_at"])
    payment_failed.send(
        sender=PaymentTransaction, transaction=transaction, reason=transaction.failure_reason
    )
    return transaction


def record_refund(
    transaction: PaymentTransaction,
    *,
    refund_id: str,
    amount: Decimal | str,
    status: str = "completed",
    reason: str = "",
    metadata: Mapping[str, Any] | None = None,
) -> PaymentRefund:
    """Record a refund from the provider. Idempotent on ``refund_id``."""
    if not refund_id:
        raise ValueError("A refund needs the provider's refund id.")

    refund, created = PaymentRefund.objects.get_or_create(
        refund_id=refund_id,
        defaults={
            "transaction": transaction,
            "amount": Decimal(str(amount)),
            "status": status,
            "reason": reason,
            "metadata": dict(metadata or {}),
            "completed_at": timezone.now() if status == "completed" else None,
        },
    )
    if not created:
        # Providers re-send refund events; only a real status change matters.
        if refund.status != status:
            refund.status = status
            refund.completed_at = timezone.now() if status == "completed" else refund.completed_at
            refund.save(update_fields=["status", "completed_at", "updated_at"])
        else:
            return refund

    if status == "completed":
        fully_refunded = transaction.amount_refunded >= transaction.amount
        if fully_refunded:
            transaction.status = "refunded"
            transaction.save(update_fields=["status", "updated_at"])

    logger.info("Refund %s recorded on payment %s.", refund_id, transaction.reference)
    payment_refunded.send(sender=PaymentTransaction, transaction=transaction, refund=refund)
    return refund
