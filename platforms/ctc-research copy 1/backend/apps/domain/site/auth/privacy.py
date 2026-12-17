"""PrivacyModalView — HTMX privacy-policy fragment (reconstructed shell).

Rendered by ``/accounts/privacy-modal/``; the original implementation is
missing from this checkout. Delegates to the shared core privacy modal view
so policy content and consent handling stay consistent.
"""

from __future__ import annotations

from django.http import HttpRequest, HttpResponse
from django.views import View

from apps.core.views.privacy import privacy_policy_modal


class PrivacyModalView(View):
    """HTMX fragment for the privacy policy modal."""

    def get(self, request: HttpRequest) -> HttpResponse:
        return privacy_policy_modal(request)
