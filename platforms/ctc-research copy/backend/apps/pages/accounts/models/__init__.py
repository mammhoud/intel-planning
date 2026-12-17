"""Accounts models — compatibility re-export layer (reconstructed).

The ``apps.pages.accounts`` app owned the canonical user-facing models in the
original codebase; its source tree is missing from this checkout and the
models now live in their consolidated homes (domain/handlers/learning). This
module re-exports them so legacy import paths keep resolving. The tag models
(``BlogTag``/``PersonTag`` ...) have no surviving source or migrations and are
exposed lazily with a clear failure (see ``tag.py``).
"""

from apps.domain.models.users.team import Team, TeamInvitation, TeamMembership  # noqa: F401
from apps.domain.models.users.users import Person  # noqa: F401
from apps.handlers.models.manage.event import Event  # noqa: F401
from apps.handlers.models.profiles.certificate import Certificate  # noqa: F401
from apps.handlers.models.profiles.message import Message  # noqa: F401
from apps.handlers.models.profiles.note import Note, SharedNote  # noqa: F401
from apps.handlers.models.profiles.privacy import (  # noqa: F401
    PrivacyConsent,
    PrivacyPolicy,
    TermsConsent,
    TermsOfService,
)
__all__ = [
    "Certificate",
    "Event",
    "Message",
    "Note",
    "Person",
    "PrivacyConsent",
    "PrivacyPolicy",
    "SharedNote",
    "Team",
    "TeamInvitation",
    "TeamMembership",
    "TermsConsent",
    "TermsOfService",
]

_LAZY_TAG_NAMES = {"BlogTag", "BlogTagCategory", "PersonTag", "PersonTagCategory"}


def __getattr__(name):
    """Expose the missing tag models with an explicit reconstruction error."""
    if name in _LAZY_TAG_NAMES:
        from . import tag  # noqa: PLC0415 — raises ImportError with context

        return getattr(tag, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
