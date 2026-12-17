"""Payment hand-off for event checkout.

The events app never stores card data. It asks a provider to create a payment
and stores only the provider reference on the registration. Three providers
are supported, selected by ``EVENTS_PAYMENT_PROVIDER`` (default ``mock``):

``mock``
    Development / free-tier default. The charge is considered captured
    immediately, so the whole checkout → confirmed flow works end-to-end
    without any external account.

``stripe``
    Card payments through Stripe Elements. Requires ``stripe`` (the SDK) plus
    ``STRIPE_SECRET_KEY`` / ``STRIPE_PUBLISHABLE_KEY``. The frontend mounts the
    Payment Element from the returned ``client_secret`` and confirms in place.

``paypal``
    Hosted PayPal checkout. Requires ``PAYPAL_CLIENT_ID`` / ``PAYPAL_CLIENT_SECRET``
    and returns the approval URL to redirect to.

Anything that is not configured raises :class:`PaymentGatewayNotConfigured`,
which the API turns into a clear ``not_configured`` error instead of a 500.
"""

from __future__ import annotations

import base64
import json
import logging
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass, field
from decimal import Decimal

from django.conf import settings

logger = logging.getLogger(__name__)


class PaymentGatewayError(Exception):
    """The provider rejected the request."""


class PaymentGatewayNotConfigured(PaymentGatewayError):
    """The selected provider has no usable credentials."""


@dataclass
class PaymentHandle:
    """What the client needs to finish (or skip) the payment step."""

    provider: str
    reference: str
    status: str = "pending"  # pending | captured | failed
    client_secret: str = ""
    publishable_key: str = ""
    approval_url: str = ""
    return_url: str = ""
    extra: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "provider": self.provider,
            "reference": self.reference,
            "status": self.status,
            "client_secret": self.client_secret or None,
            "publishable_key": self.publishable_key or None,
            "approval_url": self.approval_url or None,
            "hosted_checkout_url": self.approval_url or None,
            "return_url": self.return_url or None,
        }


def configured_provider() -> str:
    return str(getattr(settings, "EVENTS_PAYMENT_PROVIDER", "mock") or "mock").lower()


def provider_available(provider: str) -> bool:
    if provider == "mock":
        return True
    if provider == "stripe":
        return bool(
            getattr(settings, "STRIPE_SECRET_KEY", "")
            and getattr(settings, "STRIPE_PUBLISHABLE_KEY", "")
        )
    if provider == "paypal":
        return bool(
            getattr(settings, "PAYPAL_CLIENT_ID", "")
            and getattr(settings, "PAYPAL_CLIENT_SECRET", "")
        )
    return False


def available_providers() -> list[str]:
    """Providers the checkout UI may offer, default provider first."""
    ordered = [configured_provider(), "mock"]
    seen: list[str] = []
    for provider in ordered:
        if provider in seen:
            continue
        if provider_available(provider):
            seen.append(provider)
    return seen or ["mock"]


def create_payment(
    *,
    provider: str,
    amount: Decimal,
    currency: str,
    reference: str,
    email: str = "",
    description: str = "",
    return_url: str = "",
    cancel_url: str = "",
) -> PaymentHandle:
    """Create a payment (or capture it immediately for ``mock``)."""
    provider = (provider or configured_provider()).lower()
    if provider == "mock":
        return PaymentHandle(
            provider="mock",
            reference=f"mock_{uuid.uuid4().hex[:16]}",
            status="captured",
            return_url=return_url,
        )
    if provider == "stripe":
        return _create_stripe_payment(
            amount=amount,
            currency=currency,
            reference=reference,
            email=email,
            description=description,
        )
    if provider == "paypal":
        return _create_paypal_order(
            amount=amount,
            currency=currency,
            reference=reference,
            description=description,
            return_url=return_url,
            cancel_url=cancel_url,
        )
    raise PaymentGatewayError(f"Unknown payment provider: {provider}")


def refund_payment(*, provider: str, reference: str, amount: Decimal, currency: str) -> dict:
    """Refund a captured payment. ``mock`` is always refundable."""
    provider = (provider or "mock").lower()
    if provider == "mock":
        return {"amount": str(amount), "currency": currency, "status": "refunded"}
    if provider == "stripe":
        if not provider_available("stripe"):
            raise PaymentGatewayNotConfigured("Stripe is not configured.")
        try:
            import stripe  # type: ignore
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise PaymentGatewayNotConfigured("The stripe SDK is not installed.") from exc
        stripe.api_key = settings.STRIPE_SECRET_KEY
        try:
            refund = stripe.Refund.create(payment_intent=reference)
        except Exception as exc:  # pragma: no cover - provider call
            raise PaymentGatewayError(str(exc)) from exc
        return {"amount": str(amount), "currency": currency, "status": refund.status or "pending"}
    if provider == "paypal":
        if not provider_available("paypal"):
            raise PaymentGatewayNotConfigured("PayPal is not configured.")
        # PayPal refunds require the capture id, which is stored as the
        # reference after capture (see the webhook/return flow).
        try:
            _paypal_request(
                "POST",
                f"/v2/payments/captures/{reference}/refund",
                {"amount": {"value": f"{amount:.2f}", "currency_code": currency}},
            )
        except PaymentGatewayError:
            raise
        except Exception as exc:  # pragma: no cover - provider call
            raise PaymentGatewayError(str(exc)) from exc
        return {"amount": str(amount), "currency": currency, "status": "refunded"}
    raise PaymentGatewayError(f"Unknown payment provider: {provider}")


# ── Stripe ─────────────────────────────────────────────────────────────────


def _create_stripe_payment(
    *, amount: Decimal, currency: str, reference: str, email: str, description: str
) -> PaymentHandle:
    if not provider_available("stripe"):
        raise PaymentGatewayNotConfigured("Card payments are not configured yet.")
    try:
        import stripe  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise PaymentGatewayNotConfigured("The stripe SDK is not installed.") from exc

    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        intent = stripe.PaymentIntent.create(
            amount=int(round(Decimal(amount) * 100)),
            currency=currency.lower(),
            receipt_email=email or None,
            description=description or None,
            metadata={"reference": reference},
            automatic_payment_methods={"enabled": True},
        )
    except Exception as exc:  # pragma: no cover - provider call
        logger.warning("stripe PaymentIntent failed: %s", exc)
        raise PaymentGatewayError("The card payment could not be started.") from exc

    return PaymentHandle(
        provider="stripe",
        reference=intent.id,
        status="pending",
        client_secret=intent.client_secret or "",
        publishable_key=settings.STRIPE_PUBLISHABLE_KEY,
    )


# ── PayPal ─────────────────────────────────────────────────────────────────


def _paypal_base_url() -> str:
    return str(
        getattr(settings, "PAYPAL_API_BASE", "https://api-m.sandbox.paypal.com")
    ).rstrip("/")


def _paypal_token() -> str:
    if not provider_available("paypal"):
        raise PaymentGatewayNotConfigured("PayPal is not configured.")
    credentials = f"{settings.PAYPAL_CLIENT_ID}:{settings.PAYPAL_CLIENT_SECRET}"
    payload = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
    request = urllib.request.Request(
        f"{_paypal_base_url()}/v1/oauth2/token",
        data=payload,
        method="POST",
        headers={
            "Authorization": "Basic " + base64.b64encode(credentials.encode()).decode(),
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    with urllib.request.urlopen(request, timeout=15) as response:  # pragma: no cover
        return json.loads(response.read().decode())["access_token"]


def _paypal_request(method: str, path: str, body: dict) -> dict:  # pragma: no cover
    token = _paypal_token()
    request = urllib.request.Request(
        f"{_paypal_base_url()}{path}",
        data=json.dumps(body).encode(),
        method=method,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode() or "{}")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        logger.warning("paypal %s %s failed: %s", method, path, detail)
        raise PaymentGatewayError("PayPal rejected the request.") from exc


def _create_paypal_order(
    *,
    amount: Decimal,
    currency: str,
    reference: str,
    description: str,
    return_url: str,
    cancel_url: str,
) -> PaymentHandle:
    if not provider_available("paypal"):
        raise PaymentGatewayNotConfigured("PayPal is not configured.")
    body = {
        "intent": "CAPTURE",
        "purchase_units": [
            {
                "reference_id": reference,
                "description": description or reference,
                "amount": {"currency_code": currency, "value": f"{amount:.2f}"},
            }
        ],
        "application_context": {
            "return_url": return_url,
            "cancel_url": cancel_url,
            "user_action": "PAY_NOW",
        },
    }
    order = _paypal_request("POST", "/v2/checkout/orders", body)
    approval_url = ""
    for link in order.get("links", []):
        if link.get("rel") == "approve":
            approval_url = link.get("href", "")
            break
    return PaymentHandle(
        provider="paypal",
        reference=order.get("id", ""),
        status="pending",
        approval_url=approval_url,
        return_url=return_url,
    )


def capture_paypal_order(order_id: str) -> dict:
    """Capture an approved PayPal order (used by the return/webhook road)."""
    return _paypal_request("POST", f"/v2/checkout/orders/{order_id}/capture", {})
