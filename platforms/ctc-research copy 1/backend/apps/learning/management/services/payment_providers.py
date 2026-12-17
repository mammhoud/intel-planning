"""Payment providers — reconstructed registry from ``views/payments.py`` use.

The original provider implementations are missing (``management/services/``
was an empty package). The registry and provider interface below match the
payment view call sites: ``get_provider(name)``, ``initialize_payment(enrollment)``,
``verify_payment(transaction_id)``, and ``handle_webhook(payload)``.
Gateway credentials/backends must be restored from the original source.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class PaymentException(Exception):
    """Raised when a payment provider cannot be resolved or fails."""


class BasePaymentProvider:
    """Interface implemented by concrete gateways (stripe/paypal/paymo)."""

    name = "base"

    def initialize_payment(self, enrollment) -> dict:
        raise PaymentException(f"Provider {self.name!r} cannot initialize payments (stub)")

    def verify_payment(self, transaction_id: str):
        raise PaymentException(f"Provider {self.name!r} cannot verify payments (stub)")

    def handle_webhook(self, payload: dict) -> dict:
        return {"processed": False, "transaction_id": None, "status": "pending"}


class StripePaymentProvider(BasePaymentProvider):
    name = "stripe"


class PayPalPaymentProvider(BasePaymentProvider):
    name = "paypal"


class PaymoPaymentProvider(BasePaymentProvider):
    name = "paymo"


class PaymentProviderRegistry:
    """Name-based registry for payment providers."""

    _providers = {
        "stripe": StripePaymentProvider,
        "paypal": PayPalPaymentProvider,
        "paymo": PaymoPaymentProvider,
    }

    @classmethod
    def get_provider(cls, name: str) -> BasePaymentProvider:
        provider = cls._providers.get((name or "").lower())
        if provider is None:
            raise PaymentException(f"Unknown payment provider: {name!r}")
        return provider()

    @classmethod
    def register(cls, name: str, provider_cls) -> None:
        cls._providers[name.lower()] = provider_cls
