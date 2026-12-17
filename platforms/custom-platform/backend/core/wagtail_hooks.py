"""Shared Wagtail admin color theme — one palette for every admin surface.

Registers a single site-local stylesheet through Wagtail's
``insert_global_admin_css`` hook (rendered by ``admin_base.html`` via
``{% hook_output %}``). The CSS restyles the admin with the Custom Platforms
palette (deep navy ``#1B263B`` + teal ``#2F6F6B`` — the same pair
``core.catalogue.build_module`` passes as Module colors) and honours
dark mode through Wagtail's own CSS variables.

Owned here (core) so every plugin admin screen and the base Wagtail
admin share the identical theme without per-app copies.
"""

from __future__ import annotations

from django.templatetags.static import static
from django.utils.html import format_html
from wagtail import hooks


@hooks.register("insert_global_admin_css")
def structa_admin_theme() -> str:
    """One <link> to the project-local admin theme stylesheet."""
    return format_html(
        '<link rel="stylesheet" href="{}">', static("css/admin_theme.css")
    )
