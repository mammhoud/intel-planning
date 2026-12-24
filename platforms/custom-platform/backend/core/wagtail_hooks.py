"""Shared Wagtail admin color theme — one palette for every admin surface.

Registers a single site-local stylesheet through Wagtail's
``insert_global_admin_css`` hook (rendered by ``admin_base.html`` via
``{% hook_output %}``). The CSS restyles the admin with the shared Operit
palette defined in :mod:`core.theme` (also used by Unfold's ``COLORS`` and the
public Astro tokens) and honours dark mode through Wagtail's own CSS variables.

Owned here (core) so every plugin admin screen and the base Wagtail
admin share the identical theme without per-app copies.
"""

from __future__ import annotations

from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from wagtail import hooks
from wagtail.snippets.views.snippets import SnippetViewSet


class PluginStateSnippetViewSet(SnippetViewSet):
    """Wagtail CMS control for persisted plugin toggles."""

    model = "core.PluginState"
    menu_label = _("Plugin toggles")
    menu_icon = "toggle-on"
    list_display = ["plugin_name", "enabled", "updated_at"]
    list_filter = ["enabled"]
    search_fields = ["plugin_name"]


@hooks.register("insert_global_admin_css")
def structa_admin_theme() -> str:
    """One <link> to the project-local admin theme stylesheet."""
    return format_html(
        '<link rel="stylesheet" href="{}">', static("css/admin_theme.css")
    )


@hooks.register("register_snippets")
def register_core_snippets():
    """Deferred snippet registration to avoid import-time model issues."""
    from wagtail.snippets.models import register_snippet
    register_snippet(PluginStateSnippetViewSet)
