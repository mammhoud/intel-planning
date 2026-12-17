"""Payment provider settings for operit-custom-platform.

Every value resolves through the shared ``cfg()`` helper (environment variable →
Dynaconf YAML → Python fallback), so a deployment configures its providers
without editing code.

Note what is deliberately **absent**: a usable default secret. An unset key
leaves that provider *unconfigured*, and
``apps.payments.gateways.get_gateway`` then refuses to start a payment instead
of falling back to a mock — a deployment with missing credentials should fail at
the point of sale, not accept orders it can never collect.

``PAYMENTS_MOCK_MODE`` exists for local development only. It is off unless
explicitly enabled, and every mock payment logs a warning.
"""

try:  # Share the configs settings namespace so ``cfg`` resolves below.
    from configs.default import *  # noqa: F401,F403
except Exception:  # pragma: no cover - optional shared configs; shim applied below
    pass

cfg = cfg if 'cfg' in globals() else (lambda key, default=None: default)

__all__ = [
    "PAYMENTS_CURRENCY",
    "PAYMENTS_DEFAULT_PROVIDER",
    "PAYMENTS_MOCK_MODE",
    "PAYPAL_CLIENT_ID",
    "PAYPAL_CLIENT_SECRET",
    "PAYPAL_ENV",
    "PAYPAL_WEBHOOK_ID",
    "STRIPE_PUBLISHABLE_KEY",
    "STRIPE_SECRET_KEY",
    "STRIPE_WEBHOOK_SECRET",
]

# ── Stripe ──────────────────────────────────────────────────────────────
# Test-mode keys start with ``sk_test_`` / ``pk_test_``; live keys do not.
STRIPE_SECRET_KEY = cfg("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = cfg("STRIPE_PUBLISHABLE_KEY", "")
# From the webhook endpoint's signing secret (``whsec_…``); required before any
# Stripe webhook will be trusted.
STRIPE_WEBHOOK_SECRET = cfg("STRIPE_WEBHOOK_SECRET", "")

# ── PayPal ──────────────────────────────────────────────────────────────
PAYPAL_CLIENT_ID = cfg("PAYPAL_CLIENT_ID", "")
PAYPAL_CLIENT_SECRET = cfg("PAYPAL_CLIENT_SECRET", "")
# "sandbox" (default) points at api-m.sandbox.paypal.com, "live" at api-m.paypal.com.
PAYPAL_ENV = cfg("PAYPAL_ENV", "sandbox")
# The webhook's own id — PayPal's verification API needs it. Not a secret.
PAYPAL_WEBHOOK_ID = cfg("PAYPAL_WEBHOOK_ID", "")

# ── General ─────────────────────────────────────────────────────────────
# ISO 4217 code that prices are quoted in.
PAYMENTS_CURRENCY = cfg("PAYMENTS_CURRENCY", "USD")
# Provider the checkout offers first when more than one is configured.
PAYMENTS_DEFAULT_PROVIDER = cfg("PAYMENTS_DEFAULT_PROVIDER", "stripe")
# Development escape hatch: lets the checkout flow run without credentials.
# Never enable this on a deployment that takes real money.
PAYMENTS_MOCK_MODE = (
    str(cfg("PAYMENTS_MOCK_MODE", "false")).strip().lower() in {"1", "true", "yes", "on"}
)
