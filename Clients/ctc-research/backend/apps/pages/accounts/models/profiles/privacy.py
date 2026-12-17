"""Accounts profile models — re-export of the handlers privacy models."""

from apps.handlers.models.profiles.privacy import (  # noqa: F401
    PrivacyConsent,
    PrivacyPolicy,
    TermsConsent,
    TermsOfService,
)

__all__ = ["PrivacyConsent", "PrivacyPolicy", "TermsConsent", "TermsOfService"]
