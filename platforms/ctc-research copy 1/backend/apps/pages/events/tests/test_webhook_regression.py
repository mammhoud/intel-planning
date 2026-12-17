"""End-to-end webhook regression: checkout → provider callback → confirmed registration.

One hermetic path per provider. Both exercise:

* checkout returns a pending registration + a ledger row pointing at it
* the provider callback (stripped to its signed payload) transitions the
  registration to confirmed via the *real* webhook view, not a service shortcut
* replaying the same delivery is recognised as a duplicate and does nothing
* an unconfigured provider returns 503 (never a silent mock)

The callback payloads carry the reference in the envelope slot each provider
actually uses, so the webhook handler finds the payment row without any
out-of-band id passing.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import EventRegistration, TicketType
from apps.payments.models import PaymentTransaction, PaymentWebhookLog

User = get_user_model()

STRIPE_TEST_SETTINGS = dict(
    STRIPE_SECRET_KEY="sk_test_regression",
    STRIPE_WEBHOOK_SECRET="whsec_regression_test",
    PAYMENTS_MOCK_MODE=False,
)

PAYPAL_TEST_SETTINGS = dict(
    PAYPAL_CLIENT_ID="paypal-client-regression",
    PAYPAL_CLIENT_SECRET="paypal-secret-regression",
    PAYPAL_WEBHOOK_ID="WH-REGRESSION",
    PAYPAL_ENV="sandbox",
    PAYMENTS_MOCK_MODE=False,
)


def make_user(n: int) -> User:
    return User.objects.create_user(
        username=f"buyer{n}", email=f"b{n}@example.org", password="x"
    )


def make_event(**kwargs) -> Event:
    defaults = {
        "title": "Regression Symposium",
        "is_active": True,
        "status": "published",
        "location": "Hall C",
    }
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


def make_ticket(event: Event, **kwargs) -> TicketType:
    defaults = {"name": "Standard", "price": Decimal("50.00"), "currency": "USD"}
    defaults.update(kwargs)
    return TicketType.objects.create(event=event, **defaults)


def transaction_for(registration: EventRegistration) -> PaymentTransaction:
    """The ledger row for a registration, resolved through the generic target."""
    return PaymentTransaction.objects.get(
        content_type=ContentType.objects.get_for_model(EventRegistration),
        object_id=str(registration.pk),
    )


def stripe_signature(payload: bytes, secret: str) -> str:
    """Build the ``Stripe-Signature`` header Stripe itself would send."""
    timestamp = int(time.time())
    signed = f"{timestamp}.{payload.decode()}".encode()
    digest = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={digest}"


class StripeCheckoutToConfirmedRegressionTest(TestCase):
    """checkout → Stripe webhook → confirmed, plus replay + unconfigured."""

    def setUp(self):
        self.user = make_user(1)
        self.event = make_event()
        self.ticket = make_ticket(self.event, price=Decimal("50.00"))
        self.client = Client()
        self.client.force_login(self.user)
        self.checkout_url = reverse(
            "events_api:event-checkout", kwargs={"slug": self.event.slug}
        )
        self.webhook_url = reverse("payments:stripe-webhook")

    def _checkout(self, body):
        return self.client.post(
            self.checkout_url,
            data=json.dumps(body),
            content_type="application/json",
        )

    @override_settings(**STRIPE_TEST_SETTINGS)
    @patch("apps.payments.gateways.stripe.StripeGateway._client")
    def test_checkout_then_webhook_confirms_the_registration(self, mock_client):
        fake_intent = {
            "id": "pi_regression_1",
            "client_secret": "pi_regression_1_secret",
            "status": "requires_payment_method",
        }
        mock_client.return_value.PaymentIntent.create.return_value = fake_intent

        checkout = self._checkout(
            {"ticket_id": self.ticket.pk, "quantity": 1, "provider": "stripe"}
        )
        self.assertEqual(checkout.status_code, 200)
        payload = checkout.json()
        self.assertEqual(payload["registration"]["status"], "pending")
        self.assertEqual(payload["payment"]["provider"], "stripe")
        self.assertEqual(payload["payment"]["client_secret"], "pi_regression_1_secret")

        reg = EventRegistration.objects.get(pk=payload["registration"]["id"])
        self.assertEqual(reg.status, "pending")

        transaction = transaction_for(reg)
        self.assertEqual(transaction.status, "pending")
        self.assertEqual(transaction.provider, "stripe")
        self.assertEqual(transaction.transaction_id, "pi_regression_1")

        event = {
            "id": "evt_regression_1",
            "type": "payment_intent.succeeded",
            "data": {
                "object": {
                    "id": transaction.transaction_id,
                    "status": "succeeded",
                    "payment_method_types": ["card"],
                    "metadata": {"reference": transaction.reference},
                }
            },
        }
        body = json.dumps(event).encode()
        response = self.client.post(
            self.webhook_url,
            data=body,
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE=stripe_signature(body, "whsec_regression_test"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["applied"])

        reg.refresh_from_db()
        self.assertEqual(reg.status, "confirmed")
        self.assertIsNotNone(reg.confirmed_at)

        transaction.refresh_from_db()
        self.assertEqual(transaction.status, "completed")
        self.assertTrue(transaction.webhook_verified)

    @override_settings(**STRIPE_TEST_SETTINGS)
    @patch("apps.payments.gateways.stripe.StripeGateway._client")
    def test_replayed_stripe_webhook_is_duplicate_not_double_confirm(self, mock_client):
        """A provider retry must not re-confirm or re-fire."""
        mock_client.return_value.PaymentIntent.create.return_value = {
            "id": "pi_regression_replay",
            "client_secret": "pi_regression_replay_secret",
            "status": "requires_payment_method",
        }

        checkout = self._checkout(
            {"ticket_id": self.ticket.pk, "quantity": 1, "provider": "stripe"}
        )
        self.assertEqual(checkout.status_code, 200)
        reg = EventRegistration.objects.get(pk=checkout.json()["registration"]["id"])
        transaction = transaction_for(reg)

        event = {
            "id": "evt_regression_replay",
            "type": "payment_intent.succeeded",
            "data": {
                "object": {
                    "id": transaction.transaction_id,
                    "status": "succeeded",
                    "payment_method_types": ["card"],
                    "metadata": {"reference": transaction.reference},
                }
            },
        }
        body = json.dumps(event).encode()
        signature = stripe_signature(body, "whsec_regression_test")

        first = self.client.post(
            self.webhook_url,
            data=body,
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE=signature,
        )
        self.assertTrue(first.json()["applied"])

        second = self.client.post(
            self.webhook_url,
            data=body,
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE=signature,
        )
        self.assertFalse(second.json()["applied"])
        self.assertTrue(second.json()["duplicate"])
        self.assertEqual(PaymentWebhookLog.objects.count(), 1)

        reg.refresh_from_db()
        self.assertEqual(reg.status, "confirmed")
        self.assertEqual(
            PaymentTransaction.objects.filter(
                reference=transaction.reference, status="completed"
            ).count(),
            1,
        )

    @override_settings(**STRIPE_TEST_SETTINGS)
    def test_invalid_stripe_signature_is_rejected(self):
        response = self.client.post(
            self.webhook_url,
            data=json.dumps({"id": "evt_bad", "type": "payment_intent.succeeded"}),
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=deadbeef",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(PaymentWebhookLog.objects.count(), 0)

    @override_settings(STRIPE_SECRET_KEY="", PAYMENTS_MOCK_MODE=False)
    def test_unconfigured_stripe_checkout_returns_503_and_releases_the_seat(self):
        response = self._checkout({"ticket_id": self.ticket.pk, "provider": "stripe"})

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["code"], "not_configured")
        # The attempt is kept for support, but it must hold no seat.
        self.assertFalse(
            EventRegistration.objects.filter(
                user=self.user, event=self.event, status__in=["pending", "confirmed", "waitlisted"]
            ).exists()
        )


class PayPalCheckoutToConfirmedRegressionTest(TestCase):
    """checkout → PayPal webhook → confirmed, plus replay + unconfigured."""

    def setUp(self):
        self.user = make_user(2)
        self.event = make_event(title="PayPal Regression Day")
        self.ticket = make_ticket(self.event, price=Decimal("75.00"))
        self.client = Client()
        self.client.force_login(self.user)
        self.checkout_url = reverse(
            "events_api:event-checkout", kwargs={"slug": self.event.slug}
        )
        self.webhook_url = reverse("payments:paypal-webhook")

    def _checkout(self, body):
        return self.client.post(
            self.checkout_url,
            data=json.dumps(body),
            content_type="application/json",
        )

    @override_settings(**PAYPAL_TEST_SETTINGS)
    @patch("apps.payments.gateways.paypal.PayPalGateway._access_token")
    @patch("apps.payments.gateways.paypal.PayPalGateway._request")
    def test_checkout_then_webhook_confirms_the_registration(self, mock_request, mock_token):
        mock_token.return_value = "access-token-regression"
        mock_request.side_effect = _paypal_request_mock("REG_TEST_ORDER")

        checkout = self._checkout(
            {"ticket_id": self.ticket.pk, "quantity": 1, "provider": "paypal"}
        )
        self.assertEqual(checkout.status_code, 200)
        payload = checkout.json()
        self.assertEqual(payload["registration"]["status"], "pending")
        self.assertTrue(payload["payment"]["approval_url"])
        self.assertEqual(payload["payment"]["order_id"], "REG_TEST_ORDER")

        reg = EventRegistration.objects.get(pk=payload["registration"]["id"])
        self.assertEqual(reg.status, "pending")

        transaction = transaction_for(reg)
        self.assertEqual(transaction.provider, "paypal")
        self.assertEqual(transaction.transaction_id, "REG_TEST_ORDER")

        event = {
            "id": "WH_REGRESSION_1",
            "event_type": "PAYMENT.CAPTURE.COMPLETED",
            "resource": {
                "id": "CAP_REGRESSION_1",
                "custom_id": transaction.reference,
                "status": "COMPLETED",
                "links": [
                    {
                        "rel": "up",
                        "href": "https://api-m.sandbox.paypal.com/v2/payments/captures/CAP_REGRESSION_1",
                    }
                ],
            },
        }
        response = self.client.post(
            self.webhook_url,
            data=json.dumps(event),
            content_type="application/json",
            HTTP_PAYPAL_TRANSFERID="REG_TRANSFER",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["applied"])

        reg.refresh_from_db()
        self.assertEqual(reg.status, "confirmed")
        self.assertIsNotNone(reg.confirmed_at)

        transaction.refresh_from_db()
        self.assertEqual(transaction.status, "completed")
        self.assertTrue(transaction.webhook_verified)

    @override_settings(**PAYPAL_TEST_SETTINGS)
    @patch("apps.payments.gateways.paypal.PayPalGateway._access_token")
    @patch("apps.payments.gateways.paypal.PayPalGateway._request")
    def test_replayed_paypal_webhook_is_duplicate(self, mock_request, mock_token):
        mock_token.return_value = "access-token-regression"
        mock_request.side_effect = _paypal_request_mock("REG_REPLAY_ORDER")

        checkout = self._checkout(
            {"ticket_id": self.ticket.pk, "quantity": 1, "provider": "paypal"}
        )
        self.assertEqual(checkout.status_code, 200)
        reg = EventRegistration.objects.get(pk=checkout.json()["registration"]["id"])
        transaction = transaction_for(reg)

        event = {
            "id": "WH_REGRESSION_REPLAY",
            "event_type": "PAYMENT.CAPTURE.COMPLETED",
            "resource": {
                "id": "CAP_REGRESSION_REPLAY",
                "custom_id": transaction.reference,
                "status": "COMPLETED",
                "links": [
                    {
                        "rel": "up",
                        "href": "https://api-m.sandbox.paypal.com/v2/payments/captures/CAP_REGRESSION_REPLAY",
                    }
                ],
            },
        }

        first = self.client.post(
            self.webhook_url,
            data=json.dumps(event),
            content_type="application/json",
        )
        self.assertTrue(first.json()["applied"])

        second = self.client.post(
            self.webhook_url,
            data=json.dumps(event),
            content_type="application/json",
        )
        self.assertFalse(second.json()["applied"])
        self.assertTrue(second.json()["duplicate"])

        reg.refresh_from_db()
        self.assertEqual(reg.status, "confirmed")

    @override_settings(PAYPAL_CLIENT_ID="", PAYPAL_CLIENT_SECRET="", PAYMENTS_MOCK_MODE=False)
    def test_unconfigured_paypal_checkout_returns_503(self):
        response = self._checkout({"ticket_id": self.ticket.pk, "provider": "paypal"})

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["code"], "not_configured")


def _paypal_request_mock(order_id: str):
    """Serve the PayPal HTTP calls checkout + webhook verification make."""

    def side_effect(method, path, **_kwargs):
        if method == "POST" and path == "/v1/oauth2/token":
            return {"access_token": "access-token-regression"}
        if method == "POST" and path.startswith("/v2/checkout/orders"):
            return {
                "id": order_id,
                "status": "CREATED",
                "links": [
                    {
                        "rel": "self",
                        "href": f"https://api-m.sandbox.paypal.com/v2/checkout/orders/{order_id}",
                    },
                    {
                        "rel": "payer-action",
                        "href": f"https://www.sandbox.paypal.com/checkoutnow?token={order_id}",
                    },
                ],
            }
        if method == "POST" and path == "/v1/notifications/verify-webhook-signature":
            return {"verification_status": "SUCCESS"}
        raise AssertionError(f"Unexpected PayPal call: {method} {path}")

    return side_effect
