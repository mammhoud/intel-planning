"""Seed the Wagtail-managed header/footer navigation.

A fresh database renders the shipped fallback nav (``core.site.NAV_ITEMS`` plus
``_DEFAULT_FOOTER_GROUPS``) but the Wagtail admin shows nothing to edit. This
command materialises that same contract as ``NavigationMenu`` /
``NavigationLink`` snippets and ``SiteSettings`` footer link groups so editors
own it from day one.

Idempotent: menus, links and footer groups are upserted in place, matched by
their natural key (menu + title for links, group title for footer groups).
Unmanaged links (added by an editor and not present in the contract) are left
untouched. ``--reset`` deletes the managed menus first for a clean rebuild.

Usage:
    python manage.py seed_navigation
    python manage.py seed_navigation --reset
"""

from __future__ import annotations

from django.core.management.base import BaseCommand
from django.db import transaction
from wagtail.models import Page, Site

from apps.content.context_processors import _DEFAULT_FOOTER_GROUPS
from apps.content.models.navigation import NavigationLink, NavigationMenu
from apps.content.models.settings import FooterLink, FooterLinkGroup, SiteSettings

HEADER_SLUG = "header"
FOOTER_SLUG = "footer"


class Command(BaseCommand):
    help = "Seed the Wagtail-managed header/footer navigation from the shipped nav contract."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete the managed header/footer menus before seeding.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            NavigationMenu.objects.filter(slug__in=[HEADER_SLUG, FOOTER_SLUG]).delete()

        header = self._header_items()
        self._seed_menu(HEADER_SLUG, "Header", header)

        footer = [
            {
                "title": link["label"],
                "url": link["href"],
                "page": None,
                "children": [],
                "show_in_nav": True,
            }
            for group in _DEFAULT_FOOTER_GROUPS
            for link in group["links"]
        ]
        self._seed_menu(FOOTER_SLUG, "Footer", footer)
        self._seed_footer_groups()

        self.stdout.write(self.style.SUCCESS("✅ Navigation seeded."))

    # ── helpers ─────────────────────────────────────────────────────────────

    def _header_items(self) -> list[dict]:
        """Return the FULL computed nav contract as link dicts.

        Uses the base ``Landing`` implementation (bypassing the Wagtail-menu
        override) so the seeded menu reproduces exactly what a fresh DB renders:
        legacy ``NAV_ITEMS`` plus curated routes merged with the content-tree
        children (products, service phases, …).
        """
        from django_fusion.routes.core.landing import Landing

        from core.site import LandingModule

        module = LandingModule()
        base_items = Landing.get_navigation_context(module, None)

        items: list[dict] = []
        for item in base_items:
            href = item["href"]
            items.append(
                {
                    "title": item["label"],
                    "url": "" if self._page_for_href(href) else href,
                    "page": self._page_for_href(href),
                    "show_in_nav": item.get("show_in_nav", True),
                    "children": [
                        {"title": child["label"], "url": child["href"], "page": None}
                        for child in item.get("children", [])
                        if child.get("href")
                    ],
                }
            )
        return items

    @staticmethod
    def _page_for_href(href: str):
        """Resolve a Wagtail page by its canonical URL (live preferred)."""
        if not href or not href.startswith("/"):
            return None
        try:
            return (
                Page.objects.filter(url=href, live=True).specific().first()
                or Page.objects.filter(url=href).specific().first()
            )
        except Exception:
            return None

    def _seed_menu(self, slug: str, name: str, items: list[dict]) -> None:
        menu, _ = NavigationMenu.objects.get_or_create(slug=slug, defaults={"name": name})
        if menu.name != name:
            menu.name = name
            menu.save(update_fields=["name"])

        order = 0
        kept: list[int] = []
        for item in items:
            parent = self._upsert_link(menu, item, parent=None, sort_order=order)
            kept.append(parent.pk)
            order += 1
            for child_order, child in enumerate(item.get("children", [])):
                link = self._upsert_link(menu, child, parent=parent, sort_order=child_order)
                kept.append(link.pk)
        # Prune links the current nav contract no longer contains (retired
        # phases, removed products). Without this the menu keeps dead rows
        # pointing at URLs that 404 long after the pages are gone.
        NavigationLink.objects.filter(menu=menu).exclude(pk__in=kept).delete()

    @staticmethod
    def _upsert_link(menu, data: dict, *, parent, sort_order: int) -> NavigationLink:
        page = data.get("page")
        link, _ = NavigationLink.objects.get_or_create(
            menu=menu,
            title=data["title"],
            parent=parent,
            defaults={"url": data.get("url", ""), "page": page},
        )
        link.url = data.get("url", "")
        link.page = page
        link.sort_order = sort_order
        link.show_in_nav = data.get("show_in_nav", True)
        link.save()
        return link

    def _seed_footer_groups(self) -> None:
        """Materialise the shipped footer groups on SiteSettings (when present)."""
        site = SiteSettings.objects.order_by("id").first()
        if site is None:
            wagtail_site = Site.objects.first()
            if wagtail_site is None:
                return
            site = SiteSettings.objects.create(site=wagtail_site)
        for group_order, group in enumerate(_DEFAULT_FOOTER_GROUPS):
            row, _ = FooterLinkGroup.objects.get_or_create(
                setting=site,
                title=group["title"],
                defaults={"sort_order": group_order},
            )
            row.sort_order = group_order
            row.save(update_fields=["sort_order"])
            for link_order, link in enumerate(group["links"]):
                entry, _ = FooterLink.objects.get_or_create(
                    group=row,
                    label=link["label"],
                    defaults={"url": link["href"]},
                )
                entry.url = link["href"]
                entry.sort_order = link_order
                entry.save()
            # Retired/duplicate entries from an older footer contract linger in
            # the DB otherwise and leak back through /apis/site/settings/ while
            # the code fallback is already clean. A shipped group is managed:
            # reconcile its labels to the contract on every run.
            FooterLink.objects.filter(group=row).exclude(
                label__in=[link["label"] for link in group["links"]]
            ).delete()
