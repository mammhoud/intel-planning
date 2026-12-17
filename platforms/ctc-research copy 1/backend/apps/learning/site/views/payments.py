"""Legacy alias — consolidated in ``apps.learning.views.payments``."""

from apps.learning.views.payments import (  # noqa: F401
    initialize_payment,
    payment_status,
    verify_payment,
    webhook_paymo,
    webhook_paypal,
    webhook_stripe,
)

__all__ = [
    "initialize_payment",
    "payment_status",
    "verify_payment",
    "webhook_paymo",
    "webhook_paypal",
    "webhook_stripe",
]
