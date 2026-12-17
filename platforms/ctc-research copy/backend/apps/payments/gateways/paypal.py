"""PayPal gateway — real Orders v2 API, real webhook verification.

Talks to PayPal over ``requests`` (already a backend dependency) rather than
adding an SDK. Two PayPal-specific facts drive the shape of this code:

1. **Refunds are against a capture, not an order.** A PayPal webhook hands us a
   capture id; an order id is not refundable on its own. ``find_capture_id``
   bridges the two when only an order id is known.
2. **Signature verification is a server call.** PayPal does not sign a payload
   we can verify offline: we post the transmission headers back to
   ``/v1/notifications/verify-webhook-signature`` and trust only an explicit
   ``SUCCESS`` verdict.
"""

from __future__ import annotations

import json
import logging
from decimal import Decimal
from typing import Any, Mapping

import requests
from django.conf import settings

from .base import (
    PaymentGateway,
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
    PaymentIntent,
    WebhookVerificationError,
    format_amount,
)

logger = logging.getLogger(__name__)


class PayPalGateway(PaymentGateway):
    provider = "paypal"

    SANDBOX_BASE_URL = "https://api-m.sandbox.paypal.com"
    LIVE_BASE_URL = "https://api-m.paypal.com"
    REQUEST_TIMEOUT = 20

    def __init__(self) -> None:
        self.client_id = (getattr(settings, "PAYPAL_CLIENT_ID", "") or "").strip()
        self.client_secret = (getattr(settings, "PAYPAL_CLIENT_SECRET", "") or "").strip()
        self.webhook_id = (getattr(settings, "PAYPAL_WEBHOOK_ID", "") or "").strip()
        self.environment = (getattr(settings, "PAYPAL_ENV", "sandbox") or "sandbox").strip().lower()
        self.base_url = (
            self.LIVE_BASE_URL if self.environment == "live" else self.SANDBOX_BASE_URL
        )

    @property
    def is_configured(self) -> bool:
        return bool(self.client_id and self.client_secret)

    def _require_config(self) -> None:
        if not self.is_configured:
            raise PaymentGatewayNotConfigured(
                "PAYPAL_CLIENT_ID / PAYPAL_CLIENT_SECRET are not set for this environment."
            )

    # ── HTTP plumbing ───────────────────────────────────────────────────
    def _access_token(self) -> str:
        """Client-credentials OAuth2 token, valid ~9 hours."""
        self._require_config()
        try:
            response = requests.post(
                f"{self.base_url}/v1/oauth2/token",
                data={"grant_type": "client_credentials"},
                auth=(self.client_id, self.client_secret),
                timeout=self.REQUEST_TIMEOUT,
            )
        except requests.RequestException as exc:
            raise PaymentGatewayError(f"Could not reach PayPal: {exc}") from exc

        if response.status_code != 200:
            raise PaymentGatewayError(
                f"PayPal rejected the credentials (HTTP {response.status_code})."
            )
        token = response.json().get("access_token")
        if not token:
            raise PaymentGatewayError("PayPal returned no access token.")
        return str(token)

    def _request(
        self,
        method: str,
        path: str,
        *,
        payload: Mapping[str, Any] | None = None,
        request_id: str = "",
        expect: tuple[int, ...] = (200, 201),
    ) -> Mapping[str, Any]:
        self._require_config()
        headers = {
            "Authorization": f"Bearer {self._access_token()}",
            "Content-Type": "application/json",
        }
        # PayPal's idempotency key: a retried call with the same key is not
        # applied twice.
        if request_id:
            headers["PayPal-Request-Id"] = request_id

        try:
            response = requests.request(
                method,
                f"{self.base_url}{path}",
                json=dict(payload) if payload is not None else None,
                headers=headers,
                timeout=self.REQUEST_TIMEOUT,
            )
        except requests.RequestException as exc:
            raise PaymentGatewayError(f"Could not reach PayPal: {exc}") from exc

        if response.status_code not in expect:
            detail = self._error_detail(response)
            raise PaymentGatewayError(f"PayPal returned HTTP {response.status_code}: {detail}")
        try:
            return response.json()
        except ValueError as exc:
            raise PaymentGatewayError("PayPal returned a non-JSON response.") from exc

    @staticmethod
    def _error_detail(response: requests.Response) -> str:
        """Pull PayPal's human-readable error out of a failed response."""
        try:
            body = response.json()
        except ValueError:
            return (response.text or "")[:300] or "no detail"
        if isinstance(body, dict):
            for key in ("message", "error_description", "name"):
                if body.get(key):
                    return str(body[key])
            details = body.get("details")
            if isinstance(details, list) and details:
                first = details[0]
                if isinstance(first, dict):
                    return str(first.get("description") or first.get("issue") or first)
        return str(body)[:300]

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
        purchase_unit: dict[str, Any] = {
            "reference_id": reference,
            "custom_id": reference,
            # PayPal takes the amount as a decimal *string* of major units.
            "amount": {
                "currency_code": currency.upper(),
                "value": format_amount(amount, currency),
            },
        }
        experience_context: dict[str, Any] = {
            "user_action": "PAY_NOW",
            "shipping_preference": "NO_SHIPPING",
        }
        if return_url:
            experience_context["return_url"] = return_url
        if cancel_url:
            experience_context["cancel_url"] = cancel_url

        order = self._request(
            "POST",
            "/v2/checkout/orders",
            payload={
                "intent": "CAPTURE",
                "purchase_units": [purchase_unit],
                "payment_source": {"paypal": {"experience_context": experience_context}},
            },
            request_id=reference,
        )

        approval_url = ""
        for link in order.get("links", []) or []:
            if isinstance(link, dict) and link.get("rel") in {"payer-action", "approve"}:
                approval_url = str(link.get("href", ""))
                break

        return PaymentIntent(
            reference=reference,
            provider=self.provider,
            provider_id=str(order.get("id", "")),
            status=str(order.get("status", "pending")),
            approval_url=approval_url,
            raw=dict(order),
        )

    def capture_payment(self, provider_id: str) -> Mapping[str, Any]:
        return self._request(
            "POST",
            f"/v2/checkout/orders/{provider_id}/capture",
            payload={},
            request_id=f"capture-{provider_id}",
            expect=(200, 201),
        )

    def find_capture_id(self, order_id: str) -> str:
        """Return the capture id for a captured order.

        A webhook gives us the capture id directly; when only the order id is
        on hand (an admin refund, a webhook that arrived out of order) this is
        how we find what to refund.
        """
        order = self._request("GET", f"/v2/checkout/orders/{order_id}", expect=(200,))
        for unit in order.get("purchase_units", []) or []:
            payments = (unit or {}).get("payments") or {}
            for capture in payments.get("captures", []) or []:
                capture_id = (capture or {}).get("id")
                if capture_id:
                    return str(capture_id)
        raise PaymentGatewayError(f"No capture found on PayPal order {order_id}.")

    def refund_payment(
        self,
        provider_id: str,
        *,
        amount: Decimal | str | None = None,
        currency: str = "",
    ) -> Mapping[str, Any]:
        """Refund a *capture*. Pass a capture id, not an order id."""
        payload: dict[str, Any] = {}
        if amount is not None:
            if not currency:
                raise PaymentGatewayError("A currency is required to refund a partial amount.")
            payload["amount"] = {
                "currency_code": currency.upper(),
                "value": format_amount(amount, currency),
            }
        return self._request(
            "POST",
            f"/v2/payments/captures/{provider_id}/refund",
            payload=payload,
            request_id=f"refund-{provider_id}-{format_amount(amount, currency) if amount else 'full'}",
            expect=(200, 201),
        )

    # ── Webhooks ────────────────────────────────────────────────────────
    def verify_webhook(
        self,
        *,
        payload: bytes,
        headers: Mapping[str, str],
    ) -> Mapping[str, Any]:
        """Ask PayPal whether this delivery is genuine, then return it parsed."""
        if not self.webhook_id:
            raise PaymentGatewayNotConfigured(
                "PAYPAL_WEBHOOK_ID is not set; refusing to process an unverifiable webhook."
            )

        try:
            event = json.loads(payload)
        except (TypeError, ValueError) as exc:
            raise WebhookVerificationError("Webhook payload is not valid JSON.") from exc

        verification = self._request(
            "POST",
            "/v1/notifications/verify-webhook-signature",
            payload={
                "transmission_id": self._header(headers, "Paypal-Transmission-Id"),
                "transmission_time": self._header(headers, "Paypal-Transmission-Time"),
                "cert_url": self._header(headers, "Paypal-Cert-Url"),
                "auth_algo": self._header(headers, "Paypal-Auth-Algo"),
                "transmission_sig": self._header(headers, "Paypal-Transmission-Sig"),
                "webhook_id": self.webhook_id,
                "webhook_event": event,
            },
            expect=(200,),
        )
        # PayPal answers 200 either way; only an explicit verdict counts.
        if str(verification.get("verification_status", "")).upper() != "SUCCESS":
            raise WebhookVerificationError("PayPal did not confirm the webhook signature.")
        return event
