"""Structa auth adapters — headless API + HTMX fragment parity.

``EvidaraAuthAdapter`` extends the existing HTMX-aware RegistrationAdapter
(``apps.pages.accounts.adapters``) so the allauth headless JSON API and the
server-rendered fragment pages share the same account behaviour (email
confirmation routing, logout redirects, signup openness).

``EvidaraSocialAccountAdapter`` mirrors structa-landing: signup openness
delegates to the account adapter so social + email flows agree.
"""

from __future__ import annotations

from django.http import HttpRequest

from allauth.socialaccount.adapter import DefaultSocialAccountAdapter

from apps.pages.accounts.adapters import RegistrationAdapter


class EvidaraAuthAdapter(RegistrationAdapter):
    """Structa account adapter — HTMX fragments + headless JSON, one behaviour."""

    def get_logout_redirect_url(self, request: HttpRequest) -> str:
        return "/"


class EvidaraSocialAccountAdapter(DefaultSocialAccountAdapter):
    """Structa social account adapter — signup openness matches the email flow."""

    def is_open_for_signup(self, request: HttpRequest, sociallogin) -> bool:
        return EvidaraAuthAdapter(request).is_open_for_signup(request)
