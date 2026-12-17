"""Payment services — ledger writes and provider event processing."""

from .transactions import (
    find_transaction,
    mark_cancelled,
    mark_completed,
    mark_failed,
    record_refund,
    start_transaction,
)
from .webhooks import handle_event, record_webhook_delivery

__all__ = [
    "find_transaction",
    "handle_event",
    "mark_cancelled",
    "mark_completed",
    "mark_failed",
    "record_refund",
    "record_webhook_delivery",
    "send_registration_confirmation_email",
    "start_transaction",
]

#: Imported lazily from the events app so the payments app stays target-agnostic.
send_registration_confirmation_email = None  # type: ignore[assignment]
