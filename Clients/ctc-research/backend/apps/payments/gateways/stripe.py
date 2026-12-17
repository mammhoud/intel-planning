"""Stripe gateway — real PaymentIntents, real signature verification.

Uses the ``stripe`` package already declared in ``backend/pyproject.toml``.
The browser never talks to Stripe with a secret: ``create_payment`` returns the
PaymentIntent's ``client_secret``, which Stripe.js/the Payment Element consumes
directly and which is safe to hand to the page.
"""

from __future__ import annotations

import logging
from decimal import Decimal
from typing import Any, Mapping

from django.conf import settings

from .base import (
    PaymentGateway,
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
    PaymentIntent,
    WebhookVerificationError,
    to_minor_units,
)

logger = logging.getLogger(__name__)


class StripeGateway(PaymentGateway):
    provider = "stripe"

    def __init__(self) -> None:
        self.secret_key = (getattr(settings, "STRIPE_SECRET_KEY", "") or "").strip()
        self.publishable_key = (getattr(settings, "STRIPE_PUBLISHABLE_KEY", "") or "").strip()
        self.webhook_secret = (getattr(settings, "STRIPE_WEBHOOK_SECRET", "") or "").strip()

    @property
    def is_configured(self) -> bool:
        return bool(self.secret_key)

    # ── Provider access ─────────────────────────────────────────────────
    @staticmethod
    def _stripe_module():
        """Import ``stripe`` lazily so a missing package is a clear error."""
        try:
            import stripe
        except ImportError as exc:  # pragma: no cover - dependency is declared
            raise PaymentGatewayNotConfigured(
                "The 'stripe' package is not installed; add it to the backend dependencies."
            ) from exc
        return stripe

    def _client(self):
        stripe = self._stripe_module()
        if not self.is_configured:
            raise PaymentGatewayNotConfigured(
                "STRIPE_SECRET_KEY is not set for this environment."
            )
        stripe.api_key = self.secret_key
        return stripe

    # ── Money in ────────────────────────────────────────────────────────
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
        stripe = self._client()
        try:
            intent = stripe.PaymentIntent.create(
                amount=to_minor_units(amount, currency),
                currency=currency.lower(),
                # Wallets and local methods for free — the Payment Element
                # renders whatever Stripe enables for the account.
                automatic_payment_methods={"enabled": True},
                metadata={**(dict(metadata or {})), "reference": reference},
                description=reference,
                # Retrying the same logical payment must not create a second
                # charge: our reference is the idempotency key.
                idempotency_key=reference,
            )
        except Exception as exc:  # provider errors are translated, never leaked
            logger.warning("Stripe payment intent creation failed: %s", exc, exc_info=True)
            raise PaymentGatewayError(f"Stripe could not start the payment: {exc}") from exc

        data = dict(intent)
        return PaymentIntent(
            reference=reference,
            provider=self.provider,
            provider_id=str(data.get("id", "")),
            status=str(data.get("status", "pending")),
            client_secret=str(data.get("client_secret", "")),
            raw=data,
        )

    def capture_payment(self, provider_id: str) -> Mapping[str, Any]:
        stripe = self._client()
        try:
            intent = stripe.PaymentIntent.retrieve(provider_id)
            # Automatic-capture intents are already captured on success; only
            # manual-capture ones need this call.
            if str(dict(intent).get("status")) == "requires_capture":
                intent = stripe.PaymentIntent.capture(provider_id)
        except Exception as exc:
            logger.warning("Stripe capture failed for %s: %s", provider_id, exc, exc_info=True)
            raise PaymentGatewayError(f"Stripe could not capture the payment: {exc}") from exc
        return dict(intent)

    def refund_payment(
        self,
        provider_id: str,
        *,
        amount: Decimal | str | None = None,
        currency: str = "",
    ) -> Mapping[str, Any]:
        stripe = self._client()
        params: dict[str, Any] = {"payment_intent": provider_id}
        if amount is not None:
            if not currency:
                raise PaymentGatewayError("A currency is required to refund a partial amount.")
            params["amount"] = to_minor_units(amount, currency)
        try:
            refund = stripe.Refund.create(**params)
        except Exception as exc:
            logger.warning("Stripe refund failed for %s: %s", provider_id, exc, exc_info=True)
            raise PaymentGatewayError(f"Stripe could not refund the payment: {exc}") from exc
        return dict(refund)

    # ── Webhooks ────────────────────────────────────────────────────────
    def verify_webhook(
        self,
        *,
        payload: bytes,
        headers: Mapping[str, str],
    ) -> Mapping[str, Any]:
        """Verify ``Stripe-Signature`` and return the parsed event.

        Verification needs only the webhook signing secret, so this works even
        on a deployment whose API key is not yet set.
        """
        if not self.webhook_secret:
            raise PaymentGatewayNotConfigured(
                "STRIPE_WEBHOOK_SECRET is not set; refusing to process an unverifiable webhook."
            )
        signature = self._header(headers, "Stripe-Signature")
        if not signature:
            raise WebhookVerificationError("Missing Stripe-Signature header.")

        stripe = self._stripe_module()
        try:
            event = stripe.Webhook.construct_event(payload, signature, self.webhook_secret)
        except Exception as exc:
            # Bad signature, wrong secret, or a replayed payload outside the
            # tolerance window — all untrusted, all the same answer.
            raise WebhookVerificationError(f"Stripe signature verification failed: {exc}") from exc
        # stripe-python returns a resource object that refuses ``dict()``;
        # the services layer below works with plain mappings.
        if hasattr(event, "to_dict"):
            return event.to_dict()
        return dict(event)
