"""The single permission checker for every plugin surface.

Why this module exists
----------------------
The repository already ships role/permission helpers as template filters in
``django_fusion.comp.tags.user_role``.  Rather than invent a second scheme,
``can()`` is the *one* Python entry point that wraps those helpers, so
templates, viewsets, ``Application.has_view_permission()``, display conditions
and the Wagtail admin all resolve permissions identically.

The template side loads ``{% load user_role %}`` directly (or the
``fusion_conditions`` tags, which call straight into this module).

Action vocabulary
-----------------
Actions are dotted strings — ``"<resource>.<verb>"`` — declared in
:data:`ACTION_PERMISSIONS` (Django permission codename) and
:data:`ACTION_ROLES` (seeded group names).  An action passes when the user has
either the role or the Django permission, which keeps the Wagtail-editable
group model and the classic ``auth.Permission`` model in agreement.
"""

from __future__ import annotations

from typing import Any

from django.utils.translation import gettext_lazy as _

__all__ = [
    "ACTION_PERMISSIONS",
    "ACTION_ROLES",
    "ROLE_GROUPS",
    "ROLE_HIERARCHY",
    "action_choices",
    "can",
    "canonical_role",
    "has_any_role",
    "highest_role",
    "user_has_role",
    "roles_for",
]

# ── Seeded role groups ──────────────────────────────────────────────────────
# ``django_fusion.comp.tags.user_role.has_role`` looks up ``"<name> Group"``,
# so each role is seeded under that conventional name *and* checked under both
# spellings below.  ``admin`` / ``editor`` / ``student`` / ``instructor`` are
# the compatibility aliases named by ``structa-dev-multitenant.md``.
ROLE_GROUPS: dict[str, str] = {
    "Author": _("Author"),
    "Editor": _("Editor"),
    "Moderator": _("Moderator"),
}

# ── Action → Django permission codename ─────────────────────────────────────
ACTION_PERMISSIONS: dict[str, str] = {
    # Blog / articles
    "article.view": "blog.view_article",
    "article.add": "blog.add_article",
    "article.change": "blog.change_article",
    "article.delete": "blog.delete_article",
    "article.publish": "blog.publish_article",
    "article.moderate": "blog.moderate_article",
    # Portfolio
    "portfolio.view": "portfolio.view_portfolioitem",
    "portfolio.add": "portfolio.add_portfolioitem",
    "portfolio.change": "portfolio.change_portfolioitem",
    "portfolio.publish": "portfolio.publish_portfolioitem",
    # Ecomm
    "product.view": "pages.view_productpage",
    "cart.manage": "ecomm.change_cart",
    "order.view": "ecomm.view_order",
    "order.fulfill": "ecomm.change_order",
    # Learning
    "course.view": "learning.view_course",
    "course.manage": "learning.change_course",
    "enrollment.manage": "learning.change_enrollment",
}

# ── Action → allowed roles ──────────────────────────────────────────────────
# Public reads are intentionally *not* listed: they are open to everyone and
# :func:`can` returns True before consulting roles.
ACTION_ROLES: dict[str, tuple[str, ...]] = {
    "article.add": ("Author", "Editor", "Moderator"),
    "article.change": ("Author", "Editor", "Moderator"),
    "article.change.own": ("Author", "Editor", "Moderator"),
    "article.publish": ("Editor", "Moderator"),
    "article.moderate": ("Moderator",),
    "article.delete": ("Editor", "Moderator"),
    "portfolio.add": ("Author", "Editor", "Moderator"),
    "portfolio.change": ("Author", "Editor", "Moderator"),
    "portfolio.publish": ("Editor", "Moderator"),
    "course.manage": ("Editor", "Moderator"),
    "enrollment.manage": ("Editor", "Moderator"),
    "order.view": ("Editor", "Moderator"),
    "order.fulfill": ("Editor", "Moderator"),
}

#: Actions that only need an authenticated user (no role, no permission row).
AUTHENTICATED_ACTIONS: frozenset[str] = frozenset(
    {
        "cart.manage",
        "article.change.own",
    }
)

#: Actions readable by everyone, including anonymous visitors.
PUBLIC_ACTIONS: frozenset[str] = frozenset(
    {
        "article.view",
        "portfolio.view",
        "product.view",
        "course.view",
    }
)

#: Compatibility aliases → canonical role.  Seeded as separate groups so the
#: ``structa-dev-multitenant`` vocabulary keeps working without a second model.
ROLE_ALIASES: dict[str, str] = {
    "admin": "Moderator",
    "moderator": "Moderator",
    "editor": "Editor",
    "instructor": "Editor",
    "author": "Author",
    "student": "Author",
}


def _group_names(role: str) -> tuple[str, ...]:
    """Every group name that satisfies *role*.

    ``has_role`` uses the ``"<role> Group"`` convention; the lowercase alias is
    accepted too so pre-existing group data keeps working.
    """
    names = {f"{role} Group", role}
    for alias, canonical in ROLE_ALIASES.items():
        if canonical == role:
            names.add(f"{alias} Group")
            names.add(alias)
    return tuple(names)


def canonical_role(role: str) -> str | None:
    """Map any spelling (case/alias) to a canonical role name, or ``None``.

    ``user_has_role(user, "moderator")`` and ``user_has_role(user, "Moderator")``
    must resolve identically — callers hand in UI labels, not model names.
    """
    if not role:
        return None
    wanted = role.strip()
    for canonical in ROLE_GROUPS:
        if wanted.casefold() == canonical.casefold():
            return canonical
    for alias, canonical in ROLE_ALIASES.items():
        if wanted.casefold() == alias.casefold():
            return canonical
    return None


def has_any_role(user: Any, roles: tuple[str, ...] | list[str]) -> bool:
    """True when *user* belongs to any of *roles* (role or alias spelling)."""
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    try:
        from django.contrib.auth.models import Group
        from django_fusion.comp.tags.user_role import has_role

        if any(has_role(user, role) for role in roles):
            return True
        wanted: set[str] = set()
        for role in roles:
            wanted.update(_group_names(role))
        return Group.objects.filter(user=user, name__in=wanted).exists()
    except Exception:
        return False


def roles_for(action: str) -> tuple[str, ...]:
    """Roles allowed to perform *action* (empty when role-free)."""
    return ACTION_ROLES.get(action, ())


#: Authority order for the seeded role groups (higher number wins).  This is the
#: hierarchy the plan register's C2 closure records: **Django groups are the
#: single role concept** and ``core.permissions`` is the single checker — the
#: dormant ``ca_user_role`` table in the email service is deprecated (see
#: ``grant_role`` and the register entry in docs/plans/README.md §13).
ROLE_HIERARCHY: dict[str, int] = {
    "Author": 1,
    "Editor": 2,
    "Moderator": 3,
}


def user_has_role(user: Any, role: str) -> bool:
    """True when *user* holds *role* (or one of its seeded aliases).

    The role argument accepts any spelling — ``"moderator"``, ``"Moderator"``
    or the ``"admin"`` alias all resolve to the seeded Moderator group.
    """
    canonical = canonical_role(role)
    if canonical is None:
        return False
    return has_any_role(user, (canonical,))


def highest_role(user: Any) -> str | None:
    """The most privileged canonical role *user* holds, or ``None``.

    Superusers are not special-cased: they pass every ``can()`` check through
    ``is_superuser``; this helper reports the *editorial* role a member holds.
    """
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    held = [
        role
        for role in ROLE_HIERARCHY
        if user_has_role(user, role)
    ]
    if not held:
        return None
    return max(held, key=lambda role: ROLE_HIERARCHY[role])


def can(user: Any, action: str, obj: Any = None) -> bool:
    """Return True when *user* may perform *action* (optionally on *obj*).

    Resolution order:

    1. Public actions → everyone.
    2. Superuser / staff → allowed.
    3. Authenticated-only actions → any signed-in user.
    4. Declared roles for the action.
    5. The Django permission codename for the action.
    6. Object-level delegation: ``obj.has_view_permission(user)`` for
       ``*.view`` actions.
    7. Object ownership for ``*.change.own`` style actions.
    """
    if action in PUBLIC_ACTIONS:
        return True

    if user is None:
        return False

    if getattr(user, "is_superuser", False) or getattr(user, "is_staff", False):
        return True

    if not getattr(user, "is_authenticated", False):
        return False

    if action in AUTHENTICATED_ACTIONS:
        return True

    roles = ACTION_ROLES.get(action, ())
    if roles and has_any_role(user, roles):
        return True

    codename = ACTION_PERMISSIONS.get(action)
    if codename:
        try:
            if user.has_perm(codename):
                return True
        except Exception:
            pass

    # Object ownership fallback for "<verb>.own" actions and edits.
    if obj is not None and action in {"article.change.own", "article.change", "article.delete"}:
        owner = getattr(obj, "author", None) or getattr(obj, "owner", None)
        if owner is not None and getattr(owner, "pk", None) == getattr(user, "pk", None):
            return True

    if obj is not None and action.endswith(".view"):
        checker = getattr(obj, "has_view_permission", None)
        if callable(checker):
            try:
                return bool(checker(user))
            except Exception:
                return False

    return False


def action_choices() -> list[tuple[str, str]]:
    """Sorted ``(action, human label)`` pairs for admin forms."""
    return sorted((action, action.replace(".", " ").title()) for action in ACTION_PERMISSIONS)
