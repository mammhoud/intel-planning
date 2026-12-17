"""Legacy alias — consolidated in ``apps.learning.views.cart``."""

from apps.learning.views.cart import EnrollView, PaymentHistoryView  # noqa: F401

__all__ = ["EnrollView", "PaymentHistoryView"]
