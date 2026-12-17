"""A deterministic stand-in gateway for local development.

This exists so a developer with no provider credentials can still walk the whole
checkout flow. It is **never** selected in place of a configured provider: see
``apps.payments.gateways.get_gateway``, which only falls back here when
``PAYMENTS_MOCK_MODE`` is explicitly enabled *and* the real gateway lacks
credentials. Every use logs a warning.
"""

from __future__ import annotations

import json
import logging
from decimal import Decimal
from typing import Any, Mapping

from .base import PaymentGateway, PaymentIntent, WebhookVerificationError

logger = logging.getLogger(__name__)


class MockGateway(PaymentGateway):
    """Pretends to be the provider it stands in for.

    It keeps the requested ``provider`` name so the ledger still records
    *stripe*/*paypal*, which means switching to real keys changes only the
    behaviour, never the shape of the stored data.
    """

    def __init__(self, provider: str) -> None:
        if not provider:
            raise ValueError("MockGateway needs the provider name it stands in for.")
        self.provider = provider

    @property
    def is_configured(self) -> bool:
        return True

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
        logger.warning(
            "PAYMENTS_MOCK_MODE is on: creating a MOCK %s payment for %s (%s %s). "
            "No money can be collected.",
            self.provider,
            reference,
            amount,
            currency,
        )
        return PaymentIntent(
            reference=reference,
            provider=self.provider,
            provider_id=f"mock_{self.provider}_{reference}",
            status="pending",
            client_secret=f"mock_secret_{reference}",
            approval_url=f"https://example.invalid/mock-checkout/{reference}",
            raw={"mock": True, "reference": reference, "amount": str(amount), "currency": currency},
        )

    def capture_payment(self, provider_id: str) -> Mapping[str, Any]:
        return {"id": provider_id, "status": "COMPLETED", "mock": True}

    def refund_payment(
        self,
        provider_id: str,
        *,
        amount: Decimal | str | None = None,
        currency: str = "",
    ) -> Mapping[str, Any]:
        return {"id": f"mock_refund_{provider_id}", "status": "COMPLETED", "mock": True}

    def verify_webhook(
        self,
        *,
        payload: bytes,
        headers: Mapping[str, str],
    ) -> Mapping[str, Any]:
        """Accept a payload only when it carries the mock signature header.

        Mock mode must not become a way to inject arbitrary events: the
        ``X-Mock-Signature`` header has to match the transaction reference
        carried in the payload.
        """
        try:
            event = json.loads(payload)
        except (TypeError, ValueError) as exc:
            raise WebhookVerificationError("Mock webhook payload is not valid JSON.") from exc

        signature = self._header(headers, "X-Mock-Signature")
        reference = self._reference_from(event)
        if not signature or not reference or signature != f"mock-signature-{reference}":
            raise WebhookVerificationError("Mock webhook signature did not match its reference.")
        return event

    @staticmethod
    def _reference_from(event: Mapping[str, Any]) -> str:
        """Find the transaction reference in a mock event payload."""
        for candidate in (
            (event.get("data") or {}).get("object"),
            event.get("resource"),
            event,
        ):
            if isinstance(candidate, dict):
                reference = candidate.get("reference")
                if reference:
                    return str(reference)
        return ""
