"""Accounts management services — reconstructed namespace.

Exports the service classes imported from this package by the
handlers/learning code (``CertificateService``, ``NotificationService``);
``NotesService`` lives in the ``notes`` submodule (the original package
__init__ exported all three).
"""

from .certificates import CertificateService  # noqa: F401
from .notifications import NotificationService  # noqa: F401
from .person import PersonService  # noqa: F401

__all__ = ["CertificateService", "NotificationService", "PersonService"]
