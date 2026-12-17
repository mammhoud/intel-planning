"""Account-dropdown entries contributed by installed plugins.

The header account dropdown is plugin-aware: an entry appears only when its
owning plugin is actually installed (present in ``core.catalogue.PLUGINS``)
AND the signed-in user is allowed to act on it. Permission decisions delegate
to the ONE shared checker (``core.permissions.can``) — there is deliberately no
second permission implementation here.
"""

from __future__ import annotations

import logging

from core.catalogue import PLUGINS
from core.permissions import can

logger = logging.getLogger(__name__)

#: ``plugin name`` → the account entries that plugin contributes.
#:
#: Each entry is ``(label, href, icon, action)`` where ``action`` is an action
#: name understood by :func:`core.permissions.can`, or ``None`` for
#: "any signed-in user" (the dropdown itself is authenticated-only).
#:
#: Only routes that exist are listed — a plugin that has no user-facing account
#: surface simply contributes no entries rather than a dead link.
PLUGIN_PROFILE_MODULES: dict[str, tuple[tuple[str, str, str, str | None], ...]] = {
    "learning": (
        ("My courses", "/profile/settings/learning/", "menu_book", None),
        ("Learning dashboard", "/learning/dashboard/", "school", None),
    ),
    "blog": (
        ("My articles", "/profile/settings/blog/", "edit_note", None),
        ("Moderation queue", "/components/blog/moderation/", "shield", "article.moderate"),
    ),
    "ecomm": (
        ("Orders", "/components/ecomm/orders/", "shopping_bag", None),
    ),
}


def profile_modules(request) -> list[dict]:
    """Account-dropdown entries for this request, or ``[]``.

    Empty for anonymous users (and for any caller with no user). Never raises:
    the dropdown degrading to the core account links is strictly better than a
    broken header.
    """
    user = getattr(request, "user", None)
    if user is None or not getattr(user, "is_authenticated", False):
        return []

    modules: list[dict] = []
    try:
        for plugin_name, entries in PLUGIN_PROFILE_MODULES.items():
            if plugin_name not in PLUGINS:
                # The plugin is not installed in this deployment.
                continue
            for label, href, icon, action in entries:
                if action is not None and not can(user, action):
                    continue
                modules.append(
                    {
                        "label": label,
                        "href": href,
                        "icon": icon,
                        "plugin": plugin_name,
                    }
                )
    except Exception:  # pragma: no cover - the header must always render
        logger.exception("profile_modules() failed — degrading to core links only")
        return []
    return modules


__all__ = ["PLUGIN_PROFILE_MODULES", "profile_modules"]
