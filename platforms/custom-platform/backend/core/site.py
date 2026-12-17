"""
Custom Platforms Landing navigation — configured django-fusion Landing module.

Provides navigation context consumed by:
- ``apps.pages.api.navigation_api`` → GET /apis/navigation/
- Django page handlers → template context for server-rendered pages

The generic navigation logic lives in ``django_fusion.routes.core.landing.Landing``;
this module supplies the structa-landing ``nav_items``, curated dropdown
children, and the Wagtail page-tree hooks (delivery phases, hidden products).
"""

from __future__ import annotations

import logging
from typing import Any

from django_fusion.routes.core.landing import Landing

logger = logging.getLogger(__name__)

# ── Navigation ──────────────────────────────────────────────────────────────

# Ordered list of page routes that appear in the main nav.
# Each tuple is (slug, display_label, show_in_nav).
# FAQ + Privacy are intentionally NOT in the main nav — they are linked
# from the footer only (legal/support pages don't belong in the header).
NAV_ITEMS: tuple[tuple[str, str, bool], ...] = (
    ("home", "Home", False),
    ("about", "About", True),
    ("services", "Services", True),
    # Tool catalogue — the slug stays ``products`` so every existing
    # route, card link and CMS page keeps working.
    ("products", "Tools", True),
    # Shop — the ecomm storefront (catalog grid + cart). Registered in the
    # shared nav contract so every surface can link to it.
    ("shop", "Shop", True),
    # Webinars — the learning library at /webinars/. Promoted to a primary
    # header destination: the session library is a core product surface, not a
    # secondary one. It declares no children in the curated map, so it renders
    # as a flat link rather than a dropdown. (/courses/ retired in W1: it 301s
    # to /webinars/.)
    ("webinars", "Webinars", True),
    # Benefits moved under Services (/services/benefits/) — no longer a
    # top-level nav item; the Services dropdown carries the link instead.
    ("blog", "Blog", True),
    ("pricing", "Pricing", True),
    ("contact", "Contact", True),
    # Task Center is an authenticated tools route — registered in the
    # navigation contract so every surface can link to it, but not shown
    # in the public marketing header.
    ("tasks", "Tasks", False),
    # Brand, FAQ + Privacy are footer-only (legal/support identity links
    # don't belong in the header).
    ("brand", "Brand", False),
    ("faq", "FAQ", False),                 # footer only
    ("privacy", "Privacy Policy", False),  # footer only
)
# NOTE: Projects is intentionally NOT in the nav — the Projects page was
# merged into Products (/products/ carries the repo project grid and
# /projects/ redirects permanently to /products/).

# Dropdown children for nav items whose subpages are NOT all real Wagtail
# children (e.g. About → founder/startup are Astro/view-backed routes, not
# seeded pages). Merged with tree-derived children; ``href`` keys dedupe.
NAV_CHILDREN_CURATED: dict[str, list[dict[str, str]]] = {
    # NOTE: Services is deliberately absent — it moved out of About to the
    # canonical /services/ tree (its own top-level nav item with its own
    # dropdown), so listing it under About would duplicate the destination.
    "about": [
        {"label": "Team", "href": "/about/team/"},
        {"label": "Founder", "href": "/about/founder/"},
        {"label": "Startup", "href": "/about/startup/"},
    ],
    "services": [
        {"label": "Conferences", "href": "/conferences/"},
        {"label": "Webinars", "href": "/webinars/"},
        {"label": "Award nights", "href": "/award-nights/"},
        {"label": "Benefits", "href": "/services/benefits/"},
    ],
}


class LandingModule(Landing):
    """Custom Platforms Landing marketing navigation module (django-fusion Landing)."""

    title = "Custom Platforms"
    app_name = "landing_module"
    nav_items = NAV_ITEMS
    nav_children_curated = NAV_CHILDREN_CURATED

    # ── Wagtail-managed navigation (nav_source) ──────────────────────
    # Editors maintain the ``header`` menu as NavigationMenu/NavigationLink
    # snippets (apps/content/models/navigation.py). When such a menu exists it
    # is THE source of truth — including its per-link display conditions — and
    # the legacy NAV_ITEMS/curated/tree behaviour below is only the fallback
    # for a fresh database that has not seeded a menu yet.
    def get_navigation_context(self, request: Any = None) -> list[dict[str, Any]]:
        """Wagtail menu first, legacy tuple fallback (never raises)."""
        try:
            from apps.content.models.navigation import navigation_menu_items

            current_path = getattr(request, "path", "") if request else ""
            user = getattr(request, "user", None) if request else None
            items = navigation_menu_items(
                "header", user=user, current_path=current_path
            )
            if items:
                return items
        except Exception:
            logger.exception("wagtail header menu failed — falling back to NAV_ITEMS")
        return super().get_navigation_context(request)

    def tree_children(self, current_path: str) -> dict[str, list[dict[str, Any]]]:
        """Map every top-level nav slug to its dropdown children in ONE pass.

        Walks the home page's direct children (the top-level pages) once and
        collects each one's live children. Hidden products (ceptor-ai) are
        excluded; delivery phases DO appear as Services children now that
        /services/phases/* renders in place. Returns ``{}`` (or a partial
        map) on error — never raises, so navigation keeps rendering.
        """
        result: dict[str, list[dict[str, Any]]] = {}
        try:
            from apps.pages.models import HomePage

            home = HomePage.objects.first()
            if home is None:
                return result
            for top in home.get_children().live().specific():
                # NOTE: sorting happens in Python — ``nav_order`` only exists
                # on specific subclasses, so ordering the generic Page queryset
                # would raise FieldError. ``nav_order`` defaults to 100; phases
                # sort by their seeded ``phase_number``.
                children_pages = sorted(
                    top.get_children().live().specific(),
                    key=self.child_sort_key,
                )
                children: list[dict[str, Any]] = []
                for child in children_pages:
                    # Blog is a link-only nav item: the posts really are children
                    # of the Blog index in the page tree, but listing them in a
                    # dropdown would churn with every post. Excluded here so the
                    # header renders Blog as a flat link.
                    if child.__class__.__name__ == "BlogPostPage":
                        continue
                    # Delivery phases are first-class Services children and
                    # render in place at /services/phases/<slug>/.
                    # ``hidden`` excludes e.g. ceptor-ai from the Products
                    # dropdown; ``show_on_home=False`` excludes subproducts
                    # (vResume) from the top-level dropdown — both stay
                    # reachable from the /products/ catalog and pricing tabs.
                    # ``show_in_nav`` is NOT consulted (it defaults to False on
                    # ProductPage/BlogPostPage and only governs the top-level
                    # nav, never dropdown children).
                    if getattr(child, "hidden", False):
                        continue
                    if getattr(child, "show_on_home", True) is False:
                        continue
                    child_href = self.child_href(child)
                    children.append(
                        {
                            "label": child.title,
                            "href": child_href,
                            "active": current_path.rstrip("/") == child_href.rstrip("/"),
                        }
                    )
                if children:
                    result[top.slug] = children
        except Exception:
            logger.exception("navigation tree children failed — degrading to curated")
        return result

    @staticmethod
    def child_sort_key(child) -> tuple:
        """Stable sort for dropdown children.

        Delivery phases keep their seeded sequence (Discover → Build → Launch →
        Enhance) via ``phase_number``; everything else sorts by ``nav_order``
        then title.
        """
        from apps.pages.models import PhasePage

        if isinstance(child, PhasePage):
            return (0, getattr(child, "phase_number", 1), child.title)
        return (1, getattr(child, "nav_order", 100), child.title)

    @staticmethod
    def child_href(child) -> str:
        """Canonical public href for a dropdown child page.

        Most children use ``page.url`` (site-root relative). Delivery phases
        render in place under the Services tree, so they resolve to their own
        canonical ``/services/phases/<slug>/`` URL.
        """
        from apps.pages.models import PhasePage

        if isinstance(child, PhasePage):
            return f"/services/phases/{child.slug}/"
        return child.url


# Singleton instance — used by the API and page handlers.
landing_module = LandingModule()


HOME_LINK_HREFS = ("/", "/home/")


def hide_home_link(
    items: list[dict[str, Any]], page_path: str | None = None
) -> list[dict[str, Any]]:
    """Drop the redundant "Home" item while on the home page itself.

    The wordmark already links home, so the nav item is hidden on ``/`` only —
    every other page keeps it as the explicit way back. This is the single
    implementation of that rule: ``get_nav_items`` applies it to the Django
    road, and ``GET /apis/navigation/`` passes the caller's page path through
    ``get_nav_items`` so the Astro road gets the same list.
    """
    if page_path != "/":
        return items
    return [item for item in items if item.get("href") not in HOME_LINK_HREFS]


def get_nav_items(
    request: Any = None,
    *,
    visible_only: bool = True,
    translate: bool = True,
    page_path: str | None = None,
) -> list[dict[str, Any]]:
    """The ONE nav builder for every surface (page handlers, context
    processor, ``GET /apis/navigation/``).

    Pipeline: ``landing_module.get_navigation_context`` (Wagtail menu or
    legacy tuples + tree/curated children) → optional ``show_in_nav`` filter →
    optional ``PageTranslation`` label swap for the requested content
    language. Returns items in the landing contract minus ``show_in_nav``.

    ``page_path`` is the page the nav is rendered on. It defaults to the
    incoming request path; the JSON API passes it explicitly because its own
    request path is ``/apis/navigation/``.
    """
    items = [dict(item) for item in landing_module.get_navigation_context(request)]

    if visible_only:
        items = [item for item in items if item.get("show_in_nav", True)]

    # `request` is None for non-request callers such as management commands,
    # which keep the full list.
    items = hide_home_link(
        items, page_path if page_path is not None else getattr(request, "path", None)
    )

    for item in items:
        item.pop("show_in_nav", None)
        item["children"] = item.get("children") or []

    if translate and request is not None:
        _translate_nav_items(request, items)
    return items


def _translate_nav_items(request: Any, items: list[dict[str, Any]]) -> None:
    """Swap labels for the requested content language (best effort, in place).

    Shared by the handler context, the context processor and the API — the
    logic previously existed twice (apps/pages/api.py and
    apps/handlers/views.py). Missing translations keep the English label.
    """
    try:
        from wagtail.models import Page

        from apps.content.models.translations import PageTranslation
        from apps.pages.api import _requested_content_language
        from apps.pages.models import HomePage

        language = _requested_content_language(request)
        if language == "en":
            return

        landing_root = HomePage.objects.first()
        landing_pages = (
            landing_root.get_descendants(inclusive=True).live()
            if landing_root is not None
            else Page.objects.none()
        )

        def translated_label(href: str, fallback: str) -> str:
            slug = str(href or "").strip("/").split("/")[-1] or "home"
            target = landing_pages.filter(slug=slug).first()
            translation = PageTranslation.for_page(target, language) if target else None
            return translation.title if translation and translation.title else fallback

        for item in items:
            item["label"] = translated_label(item.get("href", ""), item.get("label", ""))
            for child in item.get("children", []):
                child["label"] = translated_label(
                    child.get("href", ""), child.get("label", "")
                )
    except Exception:
        logger.exception("navigation translation lookup failed")
