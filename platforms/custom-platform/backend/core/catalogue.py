"""The ordered plugin catalogue and the django-fusion ``Module`` aggregator.

``PLUGINS`` is the single declaration of which product plugins exist, in which
order they appear, what capabilities they publish and where their
``Application`` singleton lives.  Everything else — the URL mount, the admin
menu order, ``plugins_check``, ``plugins_list`` and the capability registry —
reads from here instead of keeping its own list.

The aggregated ``Module`` is mounted at ``/components/`` so plugin routes are::

    /components/blog/articles/list-fragment/
    /components/ecomm/cart/count-fragment/
    /components/portfolio/items/list-fragment/
    /components/learning/dashboard/

while the project's existing root mounts (``/learning/``, ``/apis/…``,
root-level landing pages) keep working unchanged during the transition.
"""

from __future__ import annotations

import importlib
import logging
from dataclasses import dataclass, field
from typing import Any

from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)

__all__ = [
    "PLUGINS",
    "PLUGIN_ORDER",
    "PluginEntry",
    "ROOT_MOUNTED",
    "build_module",
    "components_urlpattern",
    "enabled_plugins",
    "get_application",
    "plugin_urlpatterns",
]


@dataclass(frozen=True)
class PluginEntry:
    """One product plugin and everything needed to mount it."""

    name: str
    title: str
    icon: str
    app_label: str
    app_config: str
    site_module: str
    application_attr: str
    url_prefix: str
    capabilities: frozenset[str] = field(default_factory=frozenset)
    description: str = ""
    #: Extra source modules the plugin needs in ``INSTALLED_APPS``.
    extra_apps: tuple[str, ...] = ()

    @property
    def module_name(self) -> str:
        """Canonical module path — also the ``PluginSpec`` name."""
        return f"plugins.{self.name}"

    def loaded_application(self) -> Any:
        """Import and return the plugin's ``Application`` singleton."""
        module = importlib.import_module(self.site_module)
        return getattr(module, self.application_attr)#: Canonical render/menu order. ``learning`` first (it is the existing
#: product surface), then the newer commercial and editorial plugins.
PLUGIN_ORDER: tuple[str, ...] = ("learning", "ecomm", "blog", "portfolio")

#: Plugins already mounted at the site ROOT (``/learning/`` in urls.py).
#: build_module() skips them in the ``/components/`` aggregate — mounting
#: the same Application twice would register a duplicate ``learning`` URL
#: namespace (urls.W005) and make ``reverse("learning:…")`` resolve to the
#: /components/ path, breaking every existing link. They stay first-class
#: catalogue citizens (registry, plugins_check, menus) — only the duplicate
#: ROUTE is skipped.
ROOT_MOUNTED: frozenset[str] = frozenset({"learning"})

PLUGINS: dict[str, PluginEntry] = {
    "learning": PluginEntry(
        name="learning",
        title=_("Learning"),
        icon="school",
        app_label="learning",
        app_config="plugins.learning.apps.LearningConfig",
        site_module="plugins.learning.site",
        application_attr="learning_application",
        url_prefix="learning",
        capabilities=frozenset({"learning", "translated-content"}),
        description=_("Course catalog, enrollment, progress and learner profile."),
    ),
    "ecomm": PluginEntry(
        name="ecomm",
        title=_("Shop"),
        icon="shopping_cart",
        app_label="ecomm",
        app_config="plugins.ecomm.apps.PluginsEcommConfig",
        site_module="plugins.ecomm.site",
        application_attr="ecomm_application",
        url_prefix="ecomm",
        capabilities=frozenset({"catalog", "cart", "orders"}),
        description=_("Product catalog, session/account cart and the order queue."),
    ),
    "blog": PluginEntry(
        name="blog",
        title=_("Blog"),
        icon="doc-full",
        app_label="blog",
        app_config="plugins.blog.apps.PluginsBlogConfig",
        site_module="plugins.blog.site",
        application_attr="blog_application",
        url_prefix="blog",
        capabilities=frozenset(
            {"articles", "article-submissions", "translated-content"}
        ),
        description=_("Editorial articles with reviewer moderation and user submissions."),
    ),
    "portfolio": PluginEntry(
        name="portfolio",
        title=_("Portfolio"),
        icon="image",
        app_label="portfolio",
        app_config="plugins.portfolio.apps.PluginsPortfolioConfig",
        site_module="plugins.portfolio.site",
        application_attr="portfolio_application",
        url_prefix="portfolio",
        capabilities=frozenset({"portfolio", "translated-content"}),
        description=_("Project portfolio grid, filters and detail pages."),
    ),
}


def disabled_plugin_names() -> set[str]:
    """Plugin names disabled in the database, or an empty set when unavailable.

    ``manage.py check``, ``migrate`` and first boot query the URLconf before
    the ``core`` table exists; fall back to "all declared plugins enabled" in
    that case instead of crashing startup.
    """
    try:
        from django.db import DatabaseError

        from .models import PluginState

        return set(
            PluginState.objects.filter(enabled=False).values_list(
                "plugin_name", flat=True
            )
        )
    except (ImportError, DatabaseError):
        return set()
    except Exception:  # pragma: no cover - defensive; never break URLconf build
        logger.debug("Could not read PluginState toggles", exc_info=True)
        return set()


def plugin_is_enabled(name: str) -> bool:
    """Return whether a declared plugin is currently enabled."""
    return name not in disabled_plugin_names()


def enabled_plugins() -> tuple[PluginEntry, ...]:
    """Every declared plugin that is not disabled, in canonical order.

    A plugin whose ``Application`` cannot be imported is reported and skipped
    so one broken plugin cannot take the whole URLconf down; ``plugins_check``
    is the command that fails loudly on the same condition.
    """
    disabled = disabled_plugin_names()
    ordered: list[PluginEntry] = []
    for name in PLUGIN_ORDER:
        entry = PLUGINS.get(name)
        if entry is None:
            logger.warning("PLUGIN_ORDER lists unknown plugin %r", name)
            continue
        if name in disabled:
            continue
        ordered.append(entry)
    for name, entry in PLUGINS.items():
        if name not in PLUGIN_ORDER and name not in disabled:
            ordered.append(entry)
    return tuple(ordered)


def get_application(name: str) -> Any:
    """Return one plugin's ``Application`` singleton by plugin name."""
    entry = PLUGINS[name]
    return entry.loaded_application()


_module: Any = None


def build_module(*, force: bool = False) -> Any:
    """Build (and memoise) the aggregated :class:`~django_fusion.routes.core.sites.Module`.

    Applications that fail to import are skipped with a warning so a partially
    installed plugin set still yields a working site.
    """
    global _module
    if _module is not None and not force:
        return _module

    from django_fusion.routes.core.sites import Module

    viewsets: list[Any] = []
    for entry in enabled_plugins():
        if entry.name in ROOT_MOUNTED:
            logger.info(
                "Plugin %r is root-mounted — skipping its duplicate /components/ route",
                entry.name,
            )
            continue
        try:
            viewsets.append(entry.loaded_application())
        except Exception:
            logger.exception("Plugin %r could not be loaded — skipping its routes", entry.name)

    from core.theme import PALETTE

    _module = Module(
        title=_("Custom Platforms"),
        icon="hub",
        primary_color=PALETTE["link"],
        secondary_color=PALETTE["ink"],
        viewsets=viewsets,
    )
    return _module


def plugin_urlpatterns() -> list[Any]:
    """URL patterns for ``include()`` — safe to call at URLconf import time."""
    try:
        return list(build_module().urlpatterns)
    except Exception:
        logger.exception("Plugin module could not be built — plugin routes are disabled")
        return []


def components_urlpattern() -> Any:
    """The ``components/``-prefixed URL resolver for the aggregated module.

    ``Viewset.url_pattern`` mounts a viewset at the URLconf ROOT (its
    children carry their own ``app_name/`` prefixes) — mounting that directly
    would put blog at ``/blog/`` and hijack the existing Wagtail blog landing
    page. This helper keeps the documented contract instead:

        /components/blog/…  /components/ecomm/…  /components/portfolio/…

    Returns ``None`` when the module cannot be built so the root URLconf can
    skip the mount and keep serving the rest of the site.
    """
    from django.urls import include, path

    try:
        module = build_module()
        patterns, app_name, namespace = module.urls
        return path("components/", include((patterns, app_name), namespace=namespace))
    except Exception:
        logger.exception("Plugin module could not be built — plugin routes disabled")
        return None
