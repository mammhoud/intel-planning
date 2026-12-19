"""``plugins_enable`` — persistently enable or disable declared plugins."""

from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError

from core.catalogue import PLUGINS
from core.models import PluginState


class Command(BaseCommand):
    help = "Enable (or with --disable, disable) one or more product plugins."

    def add_arguments(self, parser):
        parser.add_argument(
            "plugins",
            nargs="+",
            help="Declared plugin names (see `manage.py plugins_list`).",
        )
        parser.add_argument(
            "--disable",
            action="store_true",
            help="Disable the named plugins instead of enabling them.",
        )

    def handle(self, *args, **options):
        names = options["plugins"]
        enabled = not options["disable"]
        unknown = [name for name in names if name not in PLUGINS]
        if unknown:
            raise CommandError(
                "Unknown plugin(s): "
                + ", ".join(unknown)
                + ". Known: "
                + ", ".join(PLUGINS)
            )
        for name in names:
            PluginState.objects.update_or_create(
                plugin_name=name, defaults={"enabled": enabled}
            )
            state = "enabled" if enabled else "disabled"
            self.stdout.write(f"{name}: {state} (takes effect on next process load)")