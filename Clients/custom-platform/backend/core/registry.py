"""Plugin capability declarations for the django-fusion plugin registry.

Reuses the existing ``register_plugin_specs`` hookspec shipped by
``django_fusion.plugins.hookspecs`` — no parallel registry is introduced.  Once
this module's ``hookimpl`` is discovered, ``django_fusion.plugins.plugins``
reports each product plugin under ``/fusion/mcp/designer/`` and can recommend a
plugin from a capability string.
"""

from __future__ import annotations

import logging

from django.utils.translation import gettext_lazy as _
from pluggy import HookimplMarker

logger = logging.getLogger(__name__)

hookimpl = HookimplMarker("django_fusion.comp")

#: Capability → human description.  ``capabilities`` is the string other code
#: asks for; ``description`` documents it in the introspection dashboard.
CAPABILITIES: dict[str, str] = {
    "articles": "Editorial articles with reviewer moderation",
    "article-submissions": "Signed-in users can submit articles for review",
    "catalog": "Product catalog browsing",
    "cart": "Session + account shopping cart",
    "orders": "Order capture and fulfilment queue",
    "portfolio": "Project portfolio grid and detail pages",
    "learning": "Course catalog, enrollment and progress",
    "translated-content": "Per-locale translated content trees",
    "display-conditions": "Role/permission/schedule gated components",
}


def plugin_specs() -> list[tuple[str, frozenset[str], str]]:
    """Return ``(name, capabilities, description)`` for every product plugin."""
    from .catalogue import PLUGINS

    specs: list[tuple[str, frozenset[str], str]] = []
    for entry in PLUGINS.values():
        if not entry.capabilities:
            continue
        specs.append((entry.module_name, frozenset(entry.capabilities), entry.description))
    return specs


@hookimpl
def register_plugin_specs(register) -> None:
    """Publish every product plugin's capabilities to the fusion registry."""
    try:
        from django_fusion.plugins.catalog import PluginSpec
    except Exception:  # pragma: no cover - older django-fusion
        logger.debug("django_fusion.plugins.catalog unavailable — skipping PluginSpec registration")
        return

    for name, capabilities, description in plugin_specs():
        register(
            PluginSpec(
                name=name,
                capabilities=capabilities,
                description=description,
            )
        )


__all__ = ["CAPABILITIES", "hookimpl", "plugin_specs", "register_plugin_specs"]
