from django import template

from apps.content.icons import resolve_icon_path

register = template.Library()


@register.simple_tag
def icon_path(value):
    """Resolve a content icon key to SVG path data for a ``<path d="...">``."""
    return resolve_icon_path(value)
