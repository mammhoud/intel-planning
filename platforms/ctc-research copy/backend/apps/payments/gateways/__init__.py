"""Gateway registry — resolve a provider name to a usable gateway.

``get_gateway`` is the single entry point the rest of the code uses. It never
silently substitutes a fake for a real provider: a missing credential is an
error unless mock mode is explicitly switched on for development.
"""

from __future__ import annotations

import logging

from django.conf import settings

from .base import (
    PaymentGateway,
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
    PaymentIntent,
    WebhookVerificationError,
    format_amount,
    to_major_units,
    to_minor_units,
)
from .mock import MockGateway
from .paypal import PayPalGateway
from .stripe import StripeGateway

logger = logging.getLogger(__name__)

#: Every supported provider. Adding one means adding a gateway and a name here.
GATEWAYS: dict[str, type[PaymentGateway]] = {
    "stripe": StripeGateway,
    "paypal": PayPalGateway,
}

#: Providers a deployment might offer, whether or not they have credentials.
PROVIDER_NAMES: tuple[str, ...] = tuple(GATEWAYS)


def get_gateway(provider: str) -> PaymentGateway:
    """Return a usable gateway for *provider*.

    Raises:
        PaymentGatewayError: the name is not a known provider.
        PaymentGatewayNotConfigured: the provider has no credentials and mock
            mode is off — the caller should surface a clear failure rather than
            accept an order that can never be collected.
    """
    key = (provider or "").strip().lower()
    gateway_class = GATEWAYS.get(key)
    if gateway_class is None:
        raise PaymentGatewayError(f"Unknown payment provider: {provider!r}")

    gateway = gateway_class()
    if gateway.is_configured:
        return gateway

    if getattr(settings, "PAYMENTS_MOCK_MODE", False):
        logger.warning(
            "%s has no credentials and PAYMENTS_MOCK_MODE is on — using the mock gateway.",
            key,
        )
        return MockGateway(provider=key)

    raise PaymentGatewayNotConfigured(
        f"Provider {key!r} is not configured in this environment."
    )


def configured_providers() -> list[str]:
    """Names of providers that can actually take money right now.

    The checkout UI uses this to offer only the buttons that will work.
    """
    ready: list[str] = []
    for name, gateway_class in GATEWAYS.items():
        if gateway_class().is_configured:
            ready.append(name)
    return ready


__all__ = [
    "GATEWAYS",
    "PROVIDER_NAMES",
    "MockGateway",
    "PaymentGateway",
    "PaymentGatewayError",
    "PaymentGatewayNotConfigured",
    "PaymentIntent",
    "PayPalGateway",
    "StripeGateway",
    "WebhookVerificationError",
    "configured_providers",
    "format_amount",
    "get_gateway",
    "to_major_units",
    "to_minor_units",
]
