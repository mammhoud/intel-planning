"""Blog-facing shortcuts over the single permission checker.

Every helper here is a one-liner delegating to
:func:`core.permissions.can` — there is intentionally no second
permission implementation. Templates use the equivalent
``{% load fusion_conditions %}`` tags over the same functions.
"""

from __future__ import annotations

from typing import Any

from core.permissions import can

__all__ = ["can_add", "can_moderate", "can_publish"]


def can_add(user: Any) -> bool:
    """Signed-in users may *submit* (the moderator gate is publish, not add)."""
    return bool(getattr(user, "is_authenticated", False)) or can(user, "article.add")


def can_publish(user: Any) -> bool:
    return can(user, "article.publish")


def can_moderate(user: Any) -> bool:
    return can(user, "article.moderate")
