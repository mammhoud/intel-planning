"""
Communication services for domain.

Handles user communications including invitations and messages. Newsletter
campaign delivery lives in the ``apps.content`` stack (see
``apps.content.services.newsletter``); the legacy ``ceptor_ai`` newsletter
models were removed 2026-09-30.

Modules:
- invitation_service: User invitation management
- message: Message sending and management
"""

from .invitation_service import InvitationService
from .message import MessageServiceBase

__all__ = [
    "InvitationService",
    "MessageServiceBase",
]
