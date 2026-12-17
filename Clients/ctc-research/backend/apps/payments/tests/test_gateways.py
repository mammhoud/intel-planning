"""Gateway tests for Stripe and PayPal."""
from decimal import Decimal
from unittest.mock import Mock, patch

from django.test import TestCase, override_settings

from apps.payments.gateways import get_gateway
from apps.payments.gateways.base import (
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
    PaymentIntent,
)
from apps.payments.gateways.mock import MockGateway
from apps.payments.gateways.paypal import PayPalGateway
from apps.payments.gateways.stripe import StripeGateway


class MockGatewayTest(TestCase):
    def test_mock_gateway_creates_payment(self):
        gateway = MockGateway(provider="stripe")
        intent = gateway.create_payment(
            amount=Decimal("10.00"),
            currency="USD",
            reference="REF123",
            return_url="http://example.com/return",
            cancel_url="http://example.com/cancel",
        )
        self.assertIsInstance(intent, PaymentIntent)
        self.assertEqual(intent.provider, "stripe")
        self.assertEqual(intent.reference, "REF123")
        self.assertTrue(intent.approval_url)


class GatewayRegistryTest(TestCase):
    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_get_gateway_returns_mock_when_mock_mode(self):
        gateway = get_gateway("stripe")
        self.assertIsInstance(gateway, MockGateway)

    @override_settings(PAYMENTS_MOCK_MODE=False)
    def test_get_gateway_stripe(self):
        with patch.object(StripeGateway, "is_configured", True):
            gateway = get_gateway("stripe")
            self.assertIsInstance(gateway, StripeGateway)

    @override_settings(PAYMENTS_MOCK_MODE=False)
    def test_get_gateway_paypal(self):
        with patch.object(PayPalGateway, "is_configured", True):
            gateway = get_gateway("paypal")
            self.assertIsInstance(gateway, PayPalGateway)

    def test_get_gateway_unknown_raises_error(self):
        with self.assertRaises(PaymentGatewayError):
            get_gateway("unknown")

    @override_settings(STRIPE_SECRET_KEY="", PAYMENTS_MOCK_MODE=False)
    def test_unconfigured_gateway_fails_explicitly_never_silently_mocks(self):
        """No credentials + mock mode off must raise, not fake success."""
        with self.assertRaises(PaymentGatewayNotConfigured):
            get_gateway("stripe")
