"""Display-condition template tags.

Thin wrappers over :func:`core.conditions.can_display` — the same
function the viewsets, ``Application.has_view_permission()`` and the nav
builders call, so a template can never disagree with the server-side check.

Usage::

    {% load fusion_conditions %}

    {% if block|may_display:request.user %}…{% endif %}
    {% display_condition block request.user as ok %}
    {% if nav_item|may_display_user:user %}…{% endif %}
"""

from __future__ import annotations

from typing import Any

from django import template

from ..conditions import can_display

register = template.Library()


@register.filter(name="may_display")
def may_display(instance: Any, user: Any = None) -> bool:
    """``{{ obj|may_display:request.user }}`` → bool."""
    return can_display(instance, user)


@register.simple_tag(name="display_condition")
def display_condition(instance: Any, user: Any = None) -> bool:
    """``{% display_condition obj request.user as ok %}`` → bool."""
    return can_display(instance, user)


@register.simple_tag(name="visible_fields")
def visible_fields(instance: Any) -> dict[str, Any]:
    """Expose the raw condition fields for debugging/JSON payloads."""
    return {
        "required_roles": list(getattr(instance, "required_roles", None) or []),
        "required_permissions": list(getattr(instance, "required_permissions", None) or []),
        "hide_when_anonymous": bool(getattr(instance, "hide_when_anonymous", False)),
        "visible_from": getattr(instance, "visible_from", None),
        "visible_until": getattr(instance, "visible_until", None),
    }
