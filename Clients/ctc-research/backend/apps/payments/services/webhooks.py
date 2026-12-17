"""Apply verified provider webhooks to the ledger.

The flow is always the same, and the order matters:

1. **Record the delivery** (``(provider, event_id)`` is unique). A provider that
   retries a delivery we already applied is recognised here and answered with a
   success so it stops retrying.
2. **Apply the event** to the transaction it concerns. Each transition is
   idempotent in :mod:`apps.payments.services.transactions`, so even a delivery
   that slipped past step 1 cannot double-confirm a purchase.
3. **Mark it processed**, or record why it failed so the delivery is retried by
   the provider rather than silently dropped.

The payments app still knows nothing about what was bought: confirming the
purchase is the job of whoever subscribed to
:data:`apps.payments.signals.payment_succeeded`.
"""

from __future__ import annotations

import logging
from decimal import Decimal
from typing import Any, Mapping

from django.db import IntegrityError
from django.utils import timezone

from ..gateways.base import to_major_units
from ..models import PaymentTransaction, PaymentWebhookLog
from .transactions import (
    find_transaction,
    mark_cancelled,
    mark_completed,
    mark_failed,
    record_refund,
)

logger = logging.getLogger(__name__)

#: Stripe events we act on. Anything else is recorded and acknowledged.
STRIPE_COMPLETED = "payment_intent.succeeded"
STRIPE_FAILED = "payment_intent.payment_failed"
STRIPE_CANCELLED = "payment_intent.canceled"
STRIPE_REFUNDED = "charge.refunded"

PAYPAL_COMPLETED = "PAYMENT.CAPTURE.COMPLETED"
PAYPAL_DENIED = "PAYMENT.CAPTURE.DENIED"
PAYPAL_REVERSED = "PAYMENT.CAPTURE.REVERSED"
PAYPAL_REFUNDED = "PAYMENT.CAPTURE.REFUNDED"


def record_webhook_delivery(
    *,
    provider: str,
    event_id: str,
    event_type: str,
    payload: Mapping[str, Any],
    verified: bool = True,
) -> tuple[PaymentWebhookLog, bool]:
    """Record a delivery, returning ``(log, created)``.

    ``created`` is False when this exact delivery was already recorded, which is
    the signal to skip applying it again.
    """
    try:
        return PaymentWebhookLog.objects.get_or_create(
            provider=provider,
            event_id=event_id,
            defaults={
                "event_type": event_type,
                "payload": dict(payload),
                "verified": verified,
            },
        )
    except IntegrityError:
        # Two deliveries raced through get_or_create; the loser reads the row.
        existing = PaymentWebhookLog.objects.get(provider=provider, event_id=event_id)
        return existing, False


def handle_event(
    *,
    provider: str,
    event: Mapping[str, Any],
) -> tuple[PaymentWebhookLog, bool]:
    """Record and apply one verified provider event.

    Returns ``(log, applied)``. ``applied`` is False for a delivery that had
    already been processed — the caller answers the provider with a success
    either way so it stops retrying.
    """
    event_id, event_type = _identify(provider, event)
    log, created = record_webhook_delivery(
        provider=provider,
        event_id=event_id,
        event_type=event_type,
        payload=event,
    )
    if not created and log.processed:
        logger.info("Duplicate %s webhook %s (%s) — already applied.", provider, event_id, event_type)
        return log, False

    log.event_type = event_type
    try:
        if provider == "stripe":
            _apply_stripe(event_type=event_type, event=event, log=log)
        elif provider == "paypal":
            _apply_paypal(event_type=event_type, event=event, log=log)
        else:
            log.error_message = f"No event handler for provider {provider!r}."
    except Exception as exc:  # noqa: BLE001 — recorded, then re-raised for the provider to retry
        log.error_message = str(exc)
        log.save(update_fields=["event_type", "error_message"])
        logger.exception("Failed to apply %s webhook %s (%s).", provider, event_id, event_type)
        raise

    log.processed = True
    log.processed_at = timezone.now()
    log.save(update_fields=["event_type", "processed", "processed_at", "transaction", "error_message"])
    return log, True


def _identify(provider: str, event: Mapping[str, Any]) -> tuple[str, str]:
    """Read the event id and type out of each provider's envelope."""
    if provider == "stripe":
        return str(event.get("id", "")), str(event.get("type", ""))
    if provider == "paypal":
        return str(event.get("id", "")), str(event.get("event_type", ""))
    return str(event.get("id", "")), str(event.get("type", ""))


def _note_missing(log: PaymentWebhookLog, provider: str, kind: str) -> None:
    """Record that an event arrived for a payment we have no row for."""
    log.error_message = (
        f"No {provider} transaction matched this {kind} event; "
        "it may belong to another environment."
    )
    logger.warning("Unmatched %s webhook: %s", provider, kind)


# ── Stripe ──────────────────────────────────────────────────────────────
#: Stripe events that change ledger state. Anything else is recorded only,
#: so an informational event never lands in the log as "unmatched".
STRIPE_HANDLED = frozenset(
    {STRIPE_COMPLETED, STRIPE_FAILED, STRIPE_CANCELLED, STRIPE_REFUNDED}
)


def _apply_stripe(*, event_type: str, event: Mapping[str, Any], log: PaymentWebhookLog) -> None:
    obj = (event.get("data") or {}).get("object") or {}
    metadata = obj.get("metadata") or {}
    reference = str(metadata.get("reference", ""))

    if event_type not in STRIPE_HANDLED:
        logger.info("Recorded informational Stripe event %s.", event_type)
        return

    if event_type == STRIPE_REFUNDED:
        charge_id = str(obj.get("id", ""))
        intent_id = str(obj.get("payment_intent", ""))
        transaction = find_transaction(provider="stripe", provider_id=intent_id, reference=reference)
        if transaction is None:
            _note_missing(log, "stripe", event_type)
            return
        log.transaction = transaction
        currency = str(obj.get("currency", transaction.currency)).upper()
        cumulative = to_major_units(obj.get("amount_refunded", 0), currency)
        # ``amount_refunded`` is cumulative across the charge, so record only
        # the part we have not booked yet.
        delta = cumulative - transaction.amount_refunded
        if delta <= 0:
            return
        refund = record_refund(
            transaction,
            refund_id=f"{charge_id}:{cumulative}",
            amount=delta,
            status="completed",
            metadata={"charge": charge_id},
        )
        logger.info("Recorded Stripe refund %s on %s.", refund.refund_id, transaction.reference)
        return

    provider_id = str(obj.get("id", ""))
    transaction = find_transaction(provider="stripe", provider_id=provider_id, reference=reference)
    if transaction is None:
        _note_missing(log, "stripe", event_type)
        return
    log.transaction = transaction

    if event_type == STRIPE_COMPLETED:
        methods = obj.get("payment_method_types") or []
        mark_completed(
            transaction,
            provider_id=provider_id,
            payment_method=str(methods[0]) if methods else "",
            webhook_verified=True,
            metadata={"stripe_status": obj.get("status", "succeeded")},
        )
    elif event_type == STRIPE_CANCELLED:
        mark_cancelled(transaction, "Cancelled at Stripe.")
    else:
        # payment_intent.payment_failed
        error = obj.get("last_payment_error") or {}
        mark_failed(
            transaction,
            str(error.get("message") or "The payment was declined."),
            webhook_verified=True,
        )


# ── PayPal ──────────────────────────────────────────────────────────────
def _apply_paypal(*, event_type: str, event: Mapping[str, Any], log: PaymentWebhookLog) -> None:
    resource = event.get("resource") or {}
    reference = str(resource.get("custom_id") or "")
    # For an order event ``resource`` *is* the order; for a capture event the
    # order id lives under supplementary_data.
    related = (resource.get("supplementary_data") or {}).get("related_ids") or {}
    order_id = str(related.get("order_id") or resource.get("id", ""))
    capture_id = str(resource.get("id", "")) if event_type != "CHECKOUT.ORDER.APPROVED" else ""

    transaction = find_transaction(provider="paypal", provider_id=order_id, reference=reference)
    if transaction is None and capture_id:
        # A capture id may have been stored at completion time.
        transaction = find_transaction(provider="paypal", provider_id=capture_id, reference=reference)
    if transaction is None:
        _note_missing(log, "paypal", event_type)
        return
    log.transaction = transaction

    if event_type == PAYPAL_COMPLETED:
        mark_completed(
            transaction,
            provider_id=order_id or capture_id,
            payment_method="paypal",
            webhook_verified=True,
            # Keep the capture id: it is what a refund must be issued against.
            metadata={"capture_id": capture_id, "paypal_status": resource.get("status", "")},
        )
    elif event_type in {PAYPAL_DENIED, PAYPAL_REVERSED}:
        mark_failed(
            transaction,
            str(resource.get("status_details", {}).get("reason") or f"PayPal reported {event_type}."),
            webhook_verified=True,
        )
    elif event_type == PAYPAL_REFUNDED:
        amount = resource.get("amount") or {}
        record_refund(
            transaction,
            refund_id=str(resource.get("id", "")),
            amount=Decimal(str(amount.get("value") or "0")),
            status="completed",
            metadata={"capture": _capture_from_refund(resource)},
        )
    else:
        # e.g. CHECKOUT.ORDER.APPROVED — worth recording, nothing to change yet.
        logger.info("Recorded informational PayPal event %s for %s.", event_type, transaction.reference)


def _capture_from_refund(resource: Mapping[str, Any]) -> str:
    """Read the capture id out of a refund resource's ``up`` link."""
    for link in resource.get("links", []) or []:
        if isinstance(link, dict) and link.get("rel") == "up":
            href = str(link.get("href", ""))
            if "/captures/" in href:
                return href.rsplit("/captures/", 1)[-1]
    return str(resource.get("capture_id") or "")


__all__ = [
    "PAYPAL_COMPLETED",
    "PAYPAL_DENIED",
    "PAYPAL_REFUNDED",
    "PAYPAL_REVERSED",
    "STRIPE_CANCELLED",
    "STRIPE_COMPLETED",
    "STRIPE_FAILED",
    "STRIPE_HANDLED",
    "STRIPE_REFUNDED",
    "handle_event",
    "record_webhook_delivery",
]
