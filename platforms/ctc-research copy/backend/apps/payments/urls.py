"""Payments URLs.

Only the provider webhook endpoints live here. Everything a browser uses
(starting a payment, showing a receipt, refunding) belongs to the feature that
owns the payable thing — the payments app exposes services, not customer-facing
routes.

Registered from ``apps/urls.py`` **before** the Wagtail catch-all, and outside
``i18n_patterns``: providers do not speak language prefixes.
"""

from django.urls import path

from .views import PayPalWebhookView, StripeWebhookView

app_name = "payments"

urlpatterns = [
    path(
        "apis/payments/webhook/stripe/",
        StripeWebhookView.as_view(),
        name="stripe-webhook",
    ),
    path(
        "apis/payments/webhook/paypal/",
        PayPalWebhookView.as_view(),
        name="paypal-webhook",
    ),
]
