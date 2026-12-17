"""
Template filters for the profile app.

``split`` splits a string on a separator and returns the parts — used by
``profile/settings/notifications.html`` to build the quiet-hours dropdown
from a ``"00|01|..."`` literal.
"""

from __future__ import annotations

from django import template

register = template.Library()


@register.filter
def split(value, separator="|"):
    """Split ``value`` on ``separator`` and return the list of parts."""
    if value is None:
        return []
    return str(value).split(separator)


@register.filter
def fragment_template(fragment_name):
    """Map a dotted fragment identifier to its template path.

    ``"profile.dashboard"`` → ``"profile/dashboard.html"`` — the same rule
    django-fusion's fragment strategy uses in ``resolve_template_name()``.
    The shell templates need the path form to ``{% include %}`` a fragment
    whose templates are plain app templates rather than components living
    under a ``components/`` directory.
    """
    if not fragment_name:
        return ""
    return f"{str(fragment_name).replace('.', '/')}.html"
