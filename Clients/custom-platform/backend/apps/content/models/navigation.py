"""Wagtail-managed navigation menus — header and footer, one contract.

Editors maintain the site's navigation as snippets instead of the previous
hardcoded tuples: a :class:`NavigationMenu` (``header`` / ``footer``) owns
:class:`NavigationLink` rows, links can nest one level (dropdown children via
``parent``), and every link carries the shared display conditions from
``core.conditions`` — role, permission, anonymous and schedule gates
evaluated by the SAME checker templates and viewsets use.

The rendered shape is the existing django-fusion landing contract so no
consumer changes::

    {"label": str, "href": str, "show_in_nav": bool, "active": bool,
     "new_tab": bool, "children": [{"label", "href", "active", "new_tab"}]}

Consumers:
- ``core.site.LandingModule.get_navigation_context`` — Wagtail menu
  first, legacy ``NAV_ITEMS`` tuple fallback when no menu is seeded.
- ``core.site.get_nav_items`` — the shared filtered + translated helper
  used by page handlers, the context processor and ``GET /apis/navigation/``.
- ``apps.content.context_processors.navigation`` — ships ``nav_items`` to
  every template that the view did not already provide.
"""

from __future__ import annotations

import logging

from django.db import models
from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, PageChooserPanel
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from core.conditions import (
    DisplayConditionMixin,
    can_display,
    visibility_field_panels,
)

logger = logging.getLogger(__name__)

__all__ = [
    "MENU_CHOICES",
    "NavigationLink",
    "NavigationLinkViewSet",
    "NavigationMenu",
    "NavigationMenuViewSet",
    "navigation_menu_items",
]

#: Menu slugs — ``header`` feeds the site header + ``/apis/navigation/``,
#: ``footer`` feeds the footer link columns.
MENU_CHOICES = [
    ("header", _("Header")),
    ("footer", _("Footer")),
]


class NavigationMenu(models.Model):
    """One navigable surface (header / footer)."""

    name = models.CharField(_("name"), max_length=100)
    slug = models.SlugField(
        _("slug"),
        unique=True,
        choices=MENU_CHOICES,
        help_text=_("Which surface this menu renders on."),
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
    ]

    class Meta:
        app_label = "content"
        ordering = ["name"]
        verbose_name = _("navigation menu")
        verbose_name_plural = _("navigation menus")

    def __str__(self) -> str:
        return f"{self.name} ({self.slug})"


class NavigationLink(DisplayConditionMixin, models.Model):
    """A nav entry — top-level when ``parent`` is empty, else a dropdown child.

    Resolution: ``page`` (Wagtail page chooser) wins over ``url``; with both
    empty the link renders as a non-navigable group label. Visibility comes
    from :class:`~core.conditions.DisplayConditionMixin` and is
evaluated with :func:`~core.conditions.can_display` — the same
    checker every plugin surface uses.
    """

    title = models.CharField(_("label"), max_length=100)
    menu = models.ForeignKey(
        NavigationMenu,
        on_delete=models.CASCADE,
        related_name="links",
        verbose_name=_("menu"),
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
        verbose_name=_("parent link"),
        help_text=_("Leave empty for a top-level item; set to nest under a dropdown."),
    )
    page = models.ForeignKey(
        "wagtailcore.Page",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name=_("page"),
        help_text=_("Link to a Wagtail page (preferred — survives URL changes)."),
    )
    url = models.CharField(
        _("URL"),
        max_length=300,
        blank=True,
        default="",
        help_text=_("Used when no page is selected, e.g. /pricing/ or https://…"),
    )
    open_in_new_tab = models.BooleanField(_("open in new tab"), default=False)
    show_in_nav = models.BooleanField(
        _("show in header nav"),
        default=True,
        help_text=_("Uncheck to keep the link in the footer only."),
    )
    sort_order = models.IntegerField(_("sort order"), default=0)

    class Meta:
        app_label = "content"
        ordering = ["sort_order", "title"]
        verbose_name = _("navigation link")
        verbose_name_plural = _("navigation links")

    def __str__(self) -> str:
        return self.title

    @property
    def href(self) -> str:
        """Public href — page URL wins, then the raw URL, else nothing."""
        if self.page_id:
            try:
                return self.page.url or ""
            except Exception:  # pragma: no cover - unsaved/deleted page edge
                return ""
        return self.url

    def as_item(self, current_path: str = "") -> dict:
        """Render this link (without children) in the landing nav contract."""
        href = self.href
        return {
            "label": self.title,
            "href": href,
            "show_in_nav": self.show_in_nav,
            "active": bool(href) and current_path.rstrip("/") == href.rstrip("/"),
            "new_tab": self.open_in_new_tab,
        }


# ═══════════════════════════════════════════════════════════════════
# Admin (snippets)
# ═══════════════════════════════════════════════════════════════════


class NavigationMenuViewSet(SnippetViewSet):
    model = NavigationMenu
    menu_label = _("Navigation")
    menu_icon = "list"
    list_display = ["name", "slug"]
    search_fields = ["name"]
    panels = NavigationMenu.panels


class NavigationLinkViewSet(SnippetViewSet):
    model = NavigationLink
    menu_label = _("Navigation")
    menu_icon = "link"
    list_display = ["title", "menu", "parent", "sort_order", "show_in_nav"]
    list_filter = ["menu", "show_in_nav"]
    search_fields = ["title", "url"]
    panels = [
        FieldPanel("title"),
        FieldPanel("menu"),
        FieldPanel("parent"),
        MultiFieldPanel(
            [
                PageChooserPanel("page"),
                FieldPanel("url"),
                FieldPanel("open_in_new_tab"),
            ],
            heading=_("Target"),
        ),
        MultiFieldPanel(
            [
                FieldPanel("show_in_nav"),
                FieldPanel("sort_order"),
            ],
            heading=_("Display"),
        ),
        *visibility_field_panels(),
    ]


register_snippet(NavigationMenuViewSet)
register_snippet(NavigationLinkViewSet)


# ═══════════════════════════════════════════════════════════════════
# Helper — landing-contract items for one menu
# ═══════════════════════════════════════════════════════════════════


def navigation_menu_items(
    slug: str,
    *,
    user=None,
    current_path: str = "",
    visible_only: bool = True,
) -> list[dict]:
    """Return the Wagtail-managed items for ``slug`` in the landing contract.

    Returns ``[]`` when no menu with that slug exists (or none of its links
    pass their display conditions) so callers can fall back to their legacy
    source — an unseeded database keeps the site working exactly as before.
    Never raises: a broken menu degrades to ``[]`` plus a logged warning.
    """
    try:
        menu = NavigationMenu.objects.filter(slug=slug).first()
        if menu is None:
            return []

        tops = list(
            menu.links.filter(parent__isnull=True)
            .select_related("page", "parent", "menu")
            .order_by("sort_order", "title")
        )
        children_by_parent: dict[int, list[NavigationLink]] = {}
        for link in menu.links.filter(parent__isnull=False).select_related("page"):
            children_by_parent.setdefault(link.parent_id, []).append(link)
        for rows in children_by_parent.values():
            rows.sort(key=lambda item: (item.sort_order, item.title))

        items: list[dict] = []
        for link in tops:
            if visible_only and not can_display(link, user):
                continue
            item = link.as_item(current_path)
            children: list[dict] = []
            for child in children_by_parent.get(link.pk, ()):
                if visible_only and not can_display(child, user):
                    continue
                child_item = child.as_item(current_path)
                if child_item["href"]:
                    children.append(child_item)
            item["children"] = children
            items.append(item)
        return items
    except Exception:
        logger.exception("navigation_menu_items(%r) failed — degrading to []", slug)
        return []
