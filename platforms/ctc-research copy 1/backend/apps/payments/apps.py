"""App configuration for the payments app."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class PaymentsConfig(AppConfig):
    # Matches every other app in this checkout; the ledger tables use big
    # integer primary keys like the rest of the database.
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.payments"
    label = "payments"
    verbose_name = _("Payments")
