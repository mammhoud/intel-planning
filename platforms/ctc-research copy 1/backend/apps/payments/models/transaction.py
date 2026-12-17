"""Payment ledger — transactions, refunds and webhook logs.

The ledger is deliberately **target-agnostic**. What is being paid for is
referenced through a generic relation (``content_type`` + ``object_id``), so
this app never imports the purchasable side. Event registrations, and anything
else that becomes payable later, attach themselves by pointing a transaction at
their own model instance.

Status transitions are owned by ``apps.payments.services``; the model exposes
only the small amount of state knowledge the rest of the code needs.
"""

import uuid
from decimal import Decimal

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

#: Prefix for locally generated references, e.g. ``PAY-9F3A1C4B7D20``.
REFERENCE_PREFIX = "PAY"


def generate_reference() -> str:
    """Return a short, unique, human-quotable payment reference.

    This is *our* handle on a payment: it is generated before the provider is
    called, so the ledger row exists even if the provider request times out, and
    it doubles as the provider idempotency key.
    """
    return f"{REFERENCE_PREFIX}-{uuid.uuid4().hex[:12].upper()}"


class PaymentTransaction(models.Model):
    """One attempt to collect one payment, with one provider.

    A target may legitimately have several transactions (a failed card, then a
    successful retry), so this is a many-to-one relation rather than a strict
    one-to-one: the *completed* transaction is what confirms a purchase.
    """

    PROVIDER_CHOICES = [
        ("stripe", _("Stripe")),
        ("paypal", _("PayPal")),
    ]

    STATUS_CHOICES = [
        ("pending", _("Pending")),
        ("processing", _("Processing")),
        ("completed", _("Completed")),
        ("failed", _("Failed")),
        ("cancelled", _("Cancelled")),
        ("refunded", _("Refunded")),
    ]

    # ── Our identifier ──────────────────────────────────────────────────
    reference = models.CharField(
        max_length=32,
        unique=True,
        default=generate_reference,
        editable=False,
        help_text=_("Locally generated payment reference (also the provider idempotency key)"),
    )

    # ── What is being paid for (generic, so this app stays decoupled) ────
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        help_text=_("Model type of the thing being paid for"),
    )
    object_id = models.CharField(
        max_length=64,
        blank=True,
        db_index=True,
        help_text=_("Primary key of the thing being paid for"),
    )
    target = GenericForeignKey("content_type", "object_id")

    # ── Provider ────────────────────────────────────────────────────────
    provider = models.CharField(
        max_length=20,
        choices=PROVIDER_CHOICES,
        help_text=_("Payment provider used"),
    )
    transaction_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        help_text=_("Provider-side identifier (PaymentIntent id, PayPal order id). "
                    "Null until the provider has accepted the request."),
    )

    # ── Amount ──────────────────────────────────────────────────────────
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text=_("Amount in the transaction currency, in major units"),
    )
    currency = models.CharField(
        max_length=3,
        default="USD",
        help_text=_("ISO 4217 currency code"),
    )

    # ── State ───────────────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text=_("Current payment status"),
    )
    payment_method = models.CharField(
        max_length=100,
        blank=True,
        help_text=_("Card, PayPal account, etc."),
    )
    failure_reason = models.TextField(
        blank=True,
        help_text=_("Why the last attempt failed — shown to support and logged"),
    )

    # ── Provider evidence ───────────────────────────────────────────────
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Provider-specific data (intent payload, capture ids, …)"),
    )
    webhook_verified = models.BooleanField(
        default=False,
        help_text=_("Whether the change of status was confirmed by a verified webhook"),
    )

    # ── Timestamps ──────────────────────────────────────────────────────
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_("When the payment completed successfully"),
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Payment Transaction")
        verbose_name_plural = _("Payment Transactions")
        indexes = [
            models.Index(fields=["provider", "status"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["content_type", "object_id"]),
        ]

    def __str__(self) -> str:
        return f"{self.get_provider_display()} {self.reference} ({self.status})"

    # ── State helpers ───────────────────────────────────────────────────
    @property
    def is_success(self) -> bool:
        return self.status == "completed"

    @property
    def is_failed(self) -> bool:
        return self.status in {"failed", "cancelled"}

    @property
    def can_retry(self) -> bool:
        """True while no attempt has succeeded and none is in flight."""
        return self.status in {"failed", "pending"}

    @property
    def amount_refunded(self) -> Decimal:
        """Total already refunded across all refunds on this transaction."""
        return sum(
            (refund.amount for refund in self.refunds.all()),
            Decimal("0.00"),
        )


class PaymentRefund(models.Model):
    """A refund against a completed transaction."""

    STATUS_CHOICES = [
        ("pending", _("Pending")),
        ("processing", _("Processing")),
        ("completed", _("Completed")),
        ("failed", _("Failed")),
    ]

    transaction = models.ForeignKey(
        PaymentTransaction,
        on_delete=models.CASCADE,
        related_name="refunds",
        help_text=_("Original payment transaction"),
    )
    refund_id = models.CharField(
        max_length=255,
        unique=True,
        help_text=_("Provider refund identifier"),
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text=_("Refunded amount in the transaction currency"),
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text=_("Refund status"),
    )
    reason = models.CharField(
        max_length=200,
        blank=True,
        help_text=_("Reason for the refund"),
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text=_("Provider-specific refund data"),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_("When the refund completed"),
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Payment Refund")
        verbose_name_plural = _("Payment Refunds")

    def __str__(self) -> str:
        return f"Refund {self.refund_id} — {self.amount} {self.transaction.currency}"


class PaymentWebhookLog(models.Model):
    """Every webhook delivery we accept, for auditing and idempotency.

    ``(provider, event_id)`` is unique: providers retry failed deliveries, and
    without that constraint a retried ``payment.succeeded`` would be applied
    twice. Recording the delivery *before* acting on it is what makes the
    handler safe to replay.
    """

    PROVIDER_CHOICES = PaymentTransaction.PROVIDER_CHOICES

    provider = models.CharField(
        max_length=20,
        choices=PROVIDER_CHOICES,
        help_text=_("Provider that sent the webhook"),
    )
    event_id = models.CharField(
        max_length=255,
        help_text=_("Provider-side event identifier"),
    )
    event_type = models.CharField(
        max_length=100,
        help_text=_("Event type, e.g. payment_intent.succeeded"),
    )
    payload = models.JSONField(
        help_text=_("Full webhook payload as received"),
    )
    verified = models.BooleanField(
        default=False,
        help_text=_("Whether the signature was verified with the provider"),
    )
    processed = models.BooleanField(
        default=False,
        help_text=_("Whether the event was applied to the ledger"),
    )
    transaction = models.ForeignKey(
        PaymentTransaction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="webhook_logs",
        help_text=_("Transaction this event was matched to, if any"),
    )
    error_message = models.TextField(
        blank=True,
        help_text=_("Why processing failed, when it did"),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_("When the event was applied"),
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Payment Webhook Log")
        verbose_name_plural = _("Payment Webhook Logs")
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "event_id"],
                name="uniq_payment_webhook_event",
            ),
        ]
        indexes = [
            models.Index(fields=["provider", "event_type"]),
            models.Index(fields=["verified", "processed"]),
        ]

    def __str__(self) -> str:
        return f"{self.get_provider_display()} {self.event_type} ({self.event_id})"
