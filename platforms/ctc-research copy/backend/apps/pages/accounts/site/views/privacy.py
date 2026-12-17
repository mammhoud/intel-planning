"""Privacy endpoints — re-export of the shared core implementation.

``apps.core.views.privacy`` holds the five privacy/consent functions
(modal renderers, accept POSTs, consent status JSON) that
``apps/pages/accounts/urls.py`` wires under ``/accounts/policy|terms|consent``.
The accounts copy lived in ``site/views/privacy.py`` (missing from this
checkout) and shared the same implementation family, so it re-exports here.
"""

from apps.core.views.privacy import (  # noqa: F401
    accept_privacy_policy,
    accept_terms,
    check_consent_status,
    privacy_policy_modal,
    terms_modal,
)

__all__ = [
    "accept_privacy_policy",
    "accept_terms",
    "check_consent_status",
    "privacy_policy_modal",
    "terms_modal",
]
