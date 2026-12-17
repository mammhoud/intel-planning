"""Signals emitted as a payment moves through its life cycle.

The payments app must not know what it is collecting money for. Whatever owns
the payable thing subscribes here and reacts — confirming an event
registration, issuing a receipt, releasing a seat. Every receiver must be
idempotent: a webhook may be replayed, and providers do retry.

Receivers are connected in the owning app's ``AppConfig.ready()``.
"""

from django.dispatch import Signal

#: Sent when a payment is confirmed as collected.
#: kwargs: ``transaction`` (PaymentTransaction)
payment_succeeded = Signal()

#: Sent when a payment attempt fails or is cancelled.
#: kwargs: ``transaction`` (PaymentTransaction), ``reason`` (str)
payment_failed = Signal()

#: Sent when a refund reaches a terminal state (completed or failed).
#: kwargs: ``transaction`` (PaymentTransaction), ``refund`` (PaymentRefund)
payment_refunded = Signal()


__all__ = [
    "payment_failed",
    "payment_refunded",
    "payment_succeeded",
]
