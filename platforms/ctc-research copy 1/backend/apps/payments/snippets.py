"""Wagtail admin viewsets for the payment ledger.

Read-mostly on purpose: the ledger is written by the payment flow, never by
hand. ``status`` stays editable so support can correct a stuck transaction, and
everything else is read-only so an audit trail cannot be rewritten from the
admin. Search and filters are built around the fields that actually identify a
payment — our reference and the provider's id.
"""

from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import FieldPanel
from wagtail.snippets.views.snippets import SnippetViewSet

from .models import PaymentRefund, PaymentTransaction, PaymentWebhookLog


class PaymentTransactionViewSet(SnippetViewSet):
    """Admin view for payment transactions."""

    model = PaymentTransaction
    name = "paymenttransaction"
    menu_label = _("Payment Transactions")
    icon = "wagtailfontawesomesvg/solid/credit-card.svg"
    menu_order = 210

    list_display = [
        "reference",
        "provider",
        "amount",
        "currency",
        "status",
        "webhook_verified",
        "created_at",
    ]
    list_filter = ["provider", "status", "webhook_verified"]
    search_fields = ["reference", "transaction_id"]
    ordering = ["-created_at"]

    panels = [
        FieldPanel("reference", read_only=True),
        FieldPanel("provider", read_only=True),
        FieldPanel("transaction_id", read_only=True),
        FieldPanel("amount", read_only=True),
        FieldPanel("currency", read_only=True),
        FieldPanel("status"),
        FieldPanel("payment_method", read_only=True),
        FieldPanel("failure_reason", read_only=True),
        FieldPanel("content_type", read_only=True),
        FieldPanel("object_id", read_only=True),
        FieldPanel("webhook_verified", read_only=True),
        FieldPanel("metadata", read_only=True),
        FieldPanel("created_at", read_only=True),
        FieldPanel("completed_at", read_only=True),
    ]


class PaymentRefundViewSet(SnippetViewSet):
    """Admin view for payment refunds."""

    model = PaymentRefund
    name = "paymentrefund"
    menu_label = _("Payment Refunds")
    icon = "wagtailfontawesomesvg/solid/rotate-left.svg"
    menu_order = 220

    list_display = [
        "refund_id",
        "amount",
        "status",
        "reason",
        "created_at",
        "completed_at",
    ]
    list_filter = ["status"]
    search_fields = ["refund_id", "transaction__reference"]
    ordering = ["-created_at"]

    panels = [
        FieldPanel("refund_id", read_only=True),
        FieldPanel("transaction", read_only=True),
        FieldPanel("amount", read_only=True),
        FieldPanel("status"),
        FieldPanel("reason"),
        FieldPanel("created_at", read_only=True),
        FieldPanel("completed_at", read_only=True),
    ]


class PaymentWebhookLogViewSet(SnippetViewSet):
    """Admin view for payment webhook deliveries."""

    model = PaymentWebhookLog
    name = "paymentwebhooklog"
    menu_label = _("Payment Webhooks")
    icon = "wagtailfontawesomesvg/solid/bell.svg"
    menu_order = 230

    list_display = [
        "event_id",
        "provider",
        "event_type",
        "verified",
        "processed",
        "created_at",
    ]
    list_filter = ["provider", "event_type", "verified", "processed"]
    search_fields = ["event_id", "event_type"]
    ordering = ["-created_at"]

    panels = [
        FieldPanel("event_id", read_only=True),
        FieldPanel("provider", read_only=True),
        FieldPanel("event_type", read_only=True),
        FieldPanel("transaction", read_only=True),
        FieldPanel("verified", read_only=True),
        FieldPanel("processed", read_only=True),
        FieldPanel("error_message", read_only=True),
        FieldPanel("created_at", read_only=True),
        FieldPanel("processed_at", read_only=True),
    ]


__all__ = [
    "PaymentRefundViewSet",
    "PaymentTransactionViewSet",
    "PaymentWebhookLogViewSet",
]
