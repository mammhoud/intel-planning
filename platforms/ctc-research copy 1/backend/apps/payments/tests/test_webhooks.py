"""Webhook tests for Stripe and PayPal."""
import hashlib
import hmac
import json
import time
from decimal import Decimal
from unittest.mock import Mock, patch

from django.test import Client, TestCase, override_settings

from apps.payments.models import PaymentTransaction, PaymentWebhookLog


class StripeWebhookTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = "/apis/payments/webhook/stripe/"

    @patch("apps.payments.views.webhooks.get_gateway")
    @patch("apps.payments.views.webhooks.handle_event")
    def test_stripe_webhook_success(self, mock_handle, mock_get_gateway):
        mock_gateway = Mock()
        mock_gateway.verify_webhook.return_value = {
            "id": "evt_123",
            "type": "payment_intent.succeeded",
            "data": {"object": {"id": "pi_123", "metadata": {"reference": "REF123"}}},
        }
        mock_get_gateway.return_value = mock_gateway
        mock_log = Mock()
        mock_log.event_id = "evt_123"
        mock_handle.return_value = (mock_log, True)

        response = self.client.post(
            self.url,
            data=json.dumps({"id": "evt_123"}),
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="sig",
        )
        self.assertEqual(response.status_code, 200)


class PayPalWebhookTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = "/apis/payments/webhook/paypal/"

    @patch("apps.payments.views.webhooks.get_gateway")
    @patch("apps.payments.views.webhooks.handle_event")
    def test_paypal_webhook_success(self, mock_handle, mock_get_gateway):
        mock_gateway = Mock()
        mock_gateway.verify_webhook.return_value = {
            "id": "WH-123",
            "event_type": "PAYMENT.CAPTURE.COMPLETED",
            "resource": {"id": "CAP123", "custom_id": "REF123"},
        }
        mock_get_gateway.return_value = mock_gateway
        mock_log = Mock()
        mock_log.event_id = "WH-123"
        mock_handle.return_value = (mock_log, True)

        response = self.client.post(
            self.url,
            data=json.dumps({"id": "WH-123"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)


@override_settings(
    STRIPE_SECRET_KEY="sk_test_dummy",
    STRIPE_WEBHOOK_SECRET="whsec_test_secret",
    PAYMENTS_MOCK_MODE=False,
)
class StripeSignatureTest(TestCase):
    """Real signature verification (stripe.Webhook.construct_event, offline)."""

    def setUp(self):
        self.client = Client()
        self.url = "/apis/payments/webhook/stripe/"
        self.transaction = PaymentTransaction.objects.create(
            provider="stripe",
            amount=Decimal("100.00"),
            currency="USD",
            status="pending",
            transaction_id="pi_sign_test",
        )
        self.event = {
            "id": "evt_sig_1",
            "type": "payment_intent.succeeded",
            "data": {
                "object": {
                    "id": "pi_sign_test",
                    "status": "succeeded",
                    "payment_method_types": ["card"],
                    "metadata": {"reference": self.transaction.reference},
                }
            },
        }
        self.payload = json.dumps(self.event)

    def _signed_headers(self, payload: str, secret: str = "whsec_test_secret") -> dict:
        ts = int(time.time())
        signature = hmac.new(
            secret.encode(), f"{ts}.{payload}".encode(), hashlib.sha256
        ).hexdigest()
        return {"HTTP_STRIPE_SIGNATURE": f"t={ts},v1={signature}"}

    def test_valid_signature_applies_once_and_replay_is_duplicate(self):
        headers = self._signed_headers(self.payload)

        first = self.client.post(
            self.url, data=self.payload.encode(), content_type="application/json", **headers
        )
        self.assertEqual(first.status_code, 200)
        self.assertTrue(first.json()["applied"])

        self.transaction.refresh_from_db()
        self.assertEqual(self.transaction.status, "completed")
        self.assertTrue(self.transaction.webhook_verified)

        # Providers retry — the replay must not transition the ledger again.
        second = self.client.post(
            self.url, data=self.payload.encode(), content_type="application/json", **headers
        )
        self.assertEqual(second.status_code, 200)
        self.assertFalse(second.json()["applied"])
        self.assertTrue(second.json()["duplicate"])
        self.assertEqual(PaymentWebhookLog.objects.count(), 1)

    def test_bad_signature_is_rejected_without_touching_the_ledger(self):
        headers = self._signed_headers(self.payload, secret="whsec_wrong_secret")
        response = self.client.post(
            self.url, data=self.payload.encode(), content_type="application/json", **headers
        )
        self.assertEqual(response.status_code, 400)
        self.transaction.refresh_from_db()
        self.assertEqual(self.transaction.status, "pending")
        self.assertEqual(PaymentWebhookLog.objects.count(), 0)

    def test_missing_signature_header_is_rejected(self):
        response = self.client.post(
            self.url, data=self.payload.encode(), content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)


@override_settings(STRIPE_SECRET_KEY="", PAYMENTS_MOCK_MODE=False)
class UnconfiguredWebhookTest(TestCase):
    def test_unconfigured_provider_answers_503(self):
        """No credentials → 503 (retry later), never a silent 200."""
        response = Client().post(
            "/apis/payments/webhook/stripe/",
            data=json.dumps({"id": "evt_x"}),
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=bad",
        )
        self.assertEqual(response.status_code, 503)
