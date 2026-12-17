"""Webhook endpoints.

These are the only public, unauthenticated entry points in the payments app, so
the rules are strict:

* **Verify before acting.** A payload that cannot prove it came from the
  provider is rejected and never touches the ledger.
* **No CSRF token.** Providers post machine-to-machine; authenticity comes from
  the signature, not from a session.
* **Status codes drive provider retries.** A 503 or a 500 means "try again
  later", a 400 means "never again", a 200 means "done". Getting this wrong
  either loses payments or replays them forever.
"""

from __future__ import annotations

import logging

from django.http import HttpRequest, JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from ..gateways import (
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
    WebhookVerificationError,
    get_gateway,
)
from ..services import handle_event

logger = logging.getLogger(__name__)


@method_decorator(csrf_exempt, name="dispatch")
class BaseWebhookView(View):
    """Verify a provider webhook, then apply it exactly once."""

    #: Provider key; set by each concrete endpoint.
    provider: str = ""
    http_method_names = ["post"]

    def post(self, request: HttpRequest, *args, **kwargs) -> JsonResponse:
        if not self.provider:
            raise NotImplementedError("A webhook view must declare its provider.")

        # ── 1. Resolve the gateway ──────────────────────────────────────
        try:
            gateway = get_gateway(self.provider)
        except PaymentGatewayNotConfigured as exc:
            logger.error("Cannot verify a %s webhook: %s", self.provider, exc)
            return JsonResponse(
                {"status": "error", "message": "Payments are not configured."}, status=503
            )
        except PaymentGatewayError as exc:
            logger.error("Unknown payment provider %r: %s", self.provider, exc)
            return JsonResponse({"status": "error", "message": "Unknown provider."}, status=400)

        # ── 2. Verify the payload ───────────────────────────────────────
        try:
            event = gateway.verify_webhook(payload=request.body, headers=request.headers)
        except PaymentGatewayNotConfigured as exc:
            logger.error("%s webhook signature secret missing: %s", self.provider, exc)
            return JsonResponse(
                {"status": "error", "message": "Cannot verify webhooks yet."}, status=503
            )
        except WebhookVerificationError as exc:
            logger.warning("Rejected a %s webhook: %s", self.provider, exc)
            return JsonResponse({"status": "error", "message": "Invalid signature."}, status=400)
        except PaymentGatewayError as exc:
            logger.error("%s webhook verification failed: %s", self.provider, exc)
            return JsonResponse(
                {"status": "error", "message": "Verification failed."}, status=503
            )

        # ── 3. Apply it, once ───────────────────────────────────────────
        try:
            log, applied = handle_event(provider=self.provider, event=event)
        except Exception:  # noqa: BLE001 — the provider should retry
            logger.exception("Failed to apply a %s webhook.", self.provider)
            return JsonResponse(
                {"status": "error", "message": "Could not process the event."}, status=500
            )

        return JsonResponse(
            {
                "status": "ok",
                "event_id": log.event_id,
                "applied": applied,
                "duplicate": not applied,
            }
        )


class StripeWebhookView(BaseWebhookView):
    provider = "stripe"


class PayPalWebhookView(BaseWebhookView):
    provider = "paypal"
