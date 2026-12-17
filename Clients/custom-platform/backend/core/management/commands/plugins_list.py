"""``plugins_list`` — print the declared plugin catalogue (order + caps)."""

from __future__ import annotations

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "List the declared product plugins, their order and capabilities."

    def handle(self, *args, **options):
        from core.catalogue import PLUGIN_ORDER, PLUGINS

        for name in PLUGIN_ORDER:
            entry = PLUGINS[name]
            caps = ", ".join(sorted(entry.capabilities)) or "—"
            self.stdout.write(
                f"{entry.icon:<14} {name:<11} /{entry.url_prefix}/  [{caps}]"
            )
            if entry.description:
                self.stdout.write(f"{'':<14} {entry.description}")
