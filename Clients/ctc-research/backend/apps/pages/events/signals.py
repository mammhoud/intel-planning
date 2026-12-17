"""Reacting to payment lifecycle signals.

The payments app knows nothing about what it is collecting money for; this
module is the owning side: a completed payment confirms the registration,
a failed one releases the seat, a refund marks the registration refunded.

Every receiver is idempotent (webhooks replay) and never raises — a broken
receiver must not make a verified webhook 500 forever.
"""

from __future__ import annotations

import logging

from django.dispatch import receiver

from apps.payments.signals import payment_failed, payment_refunded, payment_succeeded

from .models import EventRegistration
from .services import confirm, mark_refunded, release_if_unpaid

logger = logging.getLogger(__name__)


def _registration_for(transaction) -> EventRegistration | None:
    """Resolve the generic payment target back to an event registration."""
    target = getattr(transaction, "target", None)
    if isinstance(target, EventRegistration):
        return target
    return None


@receiver(payment_succeeded, dispatch_uid="events_confirm_on_payment")
def confirm_registration(sender, transaction, **kwargs):
    registration = _registration_for(transaction)
    if registration is None:
        return
    try:
        confirm(registration, payment=transaction)
    except Exception:  # noqa: BLE001 - never break the payments pipeline
        logger.exception("Could not confirm registration for payment %s.", transaction.reference)


@receiver(payment_failed, dispatch_uid="events_release_on_payment_failure")
def release_registration(sender, transaction, reason="", **kwargs):
    registration = _registration_for(transaction)
    if registration is None:
        return
    try:
        release_if_unpaid(registration, reason=str(reason or ""))
    except Exception:  # noqa: BLE001
        logger.exception("Could not release registration for payment %s.", transaction.reference)


@receiver(payment_refunded, dispatch_uid="events_mark_refunded")
def refund_registration(sender, transaction, refund=None, **kwargs):
    registration = _registration_for(transaction)
    if registration is None:
        return
    try:
        mark_refunded(registration)
    except Exception:  # noqa: BLE001
        logger.exception("Could not mark registration refunded for %s.", transaction.reference)


__all__ = ["confirm_registration", "refund_registration", "release_registration"]
