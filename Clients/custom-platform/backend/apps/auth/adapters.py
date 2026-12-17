"""
Custom Platforms Landing auth adapters — thin wrappers over allauth defaults.

The headless API (/api/auth/browser/v1/auth/login) is the primary auth path
consumed by the LoginModal (Alpine.js). Server-rendered /accounts/* pages
fall back to allauth's built-in templates unless landing-specific overrides
are added to the app's templates directory.
"""

from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.http import HttpRequest


class LandingAuthAdapter(DefaultAccountAdapter):
    """Custom Platforms Landing account adapter — uses allauth defaults."""

    def get_logout_redirect_url(self, request: HttpRequest) -> str:
        return "/"


class LandingSocialAccountAdapter(DefaultSocialAccountAdapter):
    """Custom Platforms Landing social account adapter.

    Social providers are only advertised when they actually have credentials
    (either a DB ``SocialApp`` row or a non-empty settings-backed ``APP``).
    This keeps the login/signup UI from offering GitHub/Google buttons that
    cannot complete an OAuth round-trip.
    """

    def is_open_for_signup(self, request: HttpRequest, sociallogin) -> bool:
        return LandingAuthAdapter(request).is_open_for_signup(request)

    def list_apps(self, request, provider=None, client_id=None):
        apps = super().list_apps(request, provider=provider, client_id=client_id)
        available = []
        for app in apps:
            # DB-backed apps are already gated by seed; settings-backed apps
            # may carry empty credentials — drop those.
            if not getattr(app, "client_id", "") or not getattr(app, "secret", ""):
                continue
            available.append(app)
        return available
