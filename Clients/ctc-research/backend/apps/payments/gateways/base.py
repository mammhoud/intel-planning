"""The gateway contract shared by every payment provider.

Two rules here are deliberate and load-bearing:

1. **A gateway never pretends to work.** When credentials are missing the
   gateway raises :class:`PaymentGatewayNotConfigured` instead of returning a
   mock id. The previous implementation silently fell back to
   ``mock_stripe_secret`` / ``mock_paypal_order_id``, which meant a
   misconfigured deployment accepted orders it could never collect.
2. **Amounts cross the provider boundary as integers of minor units** (or, for
   PayPal, as a decimal string), never as floats.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Mapping

#: Currencies whose smallest unit *is* the major unit. Stripe, PayPal and ISO
#: 4217 agree on this list; sending cents for these would overcharge by 100×.
ZERO_DECIMAL_CURRENCIES = frozenset(
    {
        "bif", "clp", "djf", "gnf", "jpy", "kmf", "krw", "mga", "pyg",
        "rwf", "ugx", "vnd", "vuv", "xaf", "xof", "xpf",
    }
)


class PaymentGatewayError(RuntimeError):
    """A gateway operation failed. Safe to show as a generic failure to a user."""


class PaymentGatewayNotConfigured(PaymentGatewayError):
    """The provider has no usable credentials in this environment.

    Raised rather than mocked so a misconfigured deployment fails loudly at the
    point of sale instead of accepting money it cannot collect.
    """


class WebhookVerificationError(PaymentGatewayError):
    """A webhook payload did not prove it came from the provider."""


@dataclass(frozen=True)
class PaymentIntent:
    """A payment started with a provider, in provider-neutral terms."""

    reference: str
    provider: str
    provider_id: str
    status: str = "pending"
    #: Stripe only — handed to Stripe.js in the browser; it is not a secret.
    client_secret: str = ""
    #: PayPal only — where to send the buyer to approve the order.
    approval_url: str = ""
    #: Provider's raw response, stored on the transaction for support.
    raw: Mapping[str, Any] = field(default_factory=dict)


def to_minor_units(amount: Decimal | str | float, currency: str) -> int:
    """Convert a major-unit amount to the provider's integer minor units.

    >>> to_minor_units("12.50", "usd")
    1250
    >>> to_minor_units("1200", "jpy")
    1200
    """
    value = Decimal(str(amount))
    if currency.lower() in ZERO_DECIMAL_CURRENCIES:
        return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return int((value * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def to_major_units(amount: Decimal | int | str, currency: str) -> Decimal:
    """Convert provider minor units (or a numeric value) to major units."""
    value = Decimal(str(amount))
    if currency.lower() in ZERO_DECIMAL_CURRENCIES:
        return value.quantize(Decimal("0.01"))
    return (value / 100).quantize(Decimal("0.01"))


def format_amount(amount: Decimal | str | float, currency: str) -> str:
    """Render an amount as the provider-facing decimal string (e.g. ``"12.50"``)."""
    return str(Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


class PaymentGateway(ABC):
    """Contract implemented by every provider integration.

    Implementations must be stateless between calls and must translate every
    provider-specific failure into :class:`PaymentGatewayError`, so callers
    never see a ``stripe`` or ``requests`` exception type.
    """

    #: Provider key, matching ``PaymentTransaction.PROVIDER_CHOICES``.
    provider: str = ""

    @property
    def is_configured(self) -> bool:
        """True when this gateway has usable credentials in this environment."""
        return False

    @abstractmethod
    def create_payment(
        self,
        *,
        amount: Decimal | str,
        currency: str,
        reference: str,
        return_url: str = "",
        cancel_url: str = "",
        metadata: Mapping[str, Any] | None = None,
    ) -> PaymentIntent:
        """Start a payment and return what the browser needs to finish it."""

    @abstractmethod
    def capture_payment(self, provider_id: str) -> Mapping[str, Any]:
        """Capture an authorised payment (PayPal always, Stripe only if manual)."""

    @abstractmethod
    def refund_payment(
        self,
        provider_id: str,
        *,
        amount: Decimal | str | None = None,
        currency: str = "",
    ) -> Mapping[str, Any]:
        """Refund a captured payment, in full when *amount* is omitted.

        *provider_id* must be the provider's **refundable** reference: a Stripe
        PaymentIntent id, or a PayPal capture id (an order id is not refundable
        on its own — see ``PayPalGateway.find_capture_id``).
        """

    @abstractmethod
    def verify_webhook(
        self,
        *,
        payload: bytes,
        headers: Mapping[str, str],
    ) -> Mapping[str, Any]:
        """Verify a webhook's authenticity and return the parsed event.

        Raises :class:`WebhookVerificationError` when the payload cannot be
        trusted. Implementations must never act on an unverified payload.
        """

    # ── Shared helpers ──────────────────────────────────────────────────
    @staticmethod
    def _header(headers: Mapping[str, str], name: str) -> str:
        """Read a header case-insensitively from Django's or a plain mapping."""
        if hasattr(headers, "get"):
            value = headers.get(name) or headers.get(name.lower()) or headers.get(name.upper())
            if value:
                return str(value)
            # Django's HttpHeaders is case-insensitive already; fall back to a scan.
        wanted = name.lower()
        for key, value in (headers or {}).items():
            if str(key).lower() == wanted:
                return str(value)
        return ""
