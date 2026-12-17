"""Domain auth views — reconstructed exports.

``apps.domain.site`` star-imports this package for its canonical
``LoginView`` export; the original domain auth views are missing from this
checkout.
"""

from __future__ import annotations

from django.contrib.auth.views import LoginView as DjangoLoginView

from .privacy import PrivacyModalView  # noqa: F401 — re-exported auth surface

__all__ = ["LoginView", "PrivacyModalView"]


class LoginView(DjangoLoginView):
    """Canonical domain login view (allauth-backed login lives in accounts)."""

    template_name = "account/login.html"
