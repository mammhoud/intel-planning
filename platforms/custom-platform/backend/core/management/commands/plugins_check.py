"""``plugins_check`` — fail loudly when a declared plugin cannot load.

Reads the single catalogue (``core.catalogue``) and verifies, for
every declared plugin:

* its package + ``site.py`` import,
* its ``Application`` singleton resolves,
* its AppConfig label is installed exactly once in ``INSTALLED_APPS``.

Exit code 1 on any failure so CI/Makefile targets can gate on it.
"""

from __future__ import annotations

import importlib

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Verify every declared plugin imports, resolves and is installed."

    def handle(self, *args, **options):
        from core.catalogue import PLUGIN_ORDER, PLUGINS

        failures: list[str] = []
        for name in PLUGIN_ORDER:
            entry = PLUGINS[name]
            ok = True

            # 1. site.py + Application singleton
            try:
                module = importlib.import_module(entry.site_module)
                application = getattr(module, entry.application_attr)
                if application is None:
                    raise AttributeError(
                        f"{entry.site_module} has no {entry.application_attr}"
                    )
                self.stdout.write(
                    self.style.SUCCESS(f"✓ {name}: {entry.application_attr} loaded")
                )
            except Exception as exc:
                ok = False
                failures.append(f"{name}: {exc}")
                self.stdout.write(self.style.ERROR(f"✗ {name}: {exc}"))

            # 2. AppConfig label installed exactly once
            matching = [a for a in apps.get_app_configs() if a.label == entry.app_label]
            if len(matching) != 1:
                ok = False
                failures.append(
                    f"{name}: app_label {entry.app_label!r} installed "
                    f"{len(matching)} times"
                )
                self.stdout.write(
                    self.style.ERROR(
                        f"✗ {name}: label {entry.app_label!r} ×{len(matching)}"
                    )
                )
            elif matching[0].name != f"plugins.{name}" and name in {
                e.name for e in PLUGINS.values()
            }:
                # learning keeps its historical module path? No — all moved.
                if matching[0].name != entry.app_config.rsplit(".", 2)[0]:
                    self.stdout.write(
                        self.style.WARNING(
                            f"! {name}: label lives at {matching[0].name} "
                            f"(expected plugins.{name})"
                        )
                    )

            if ok:
                continue

        if failures:
            raise CommandError(
                f"{len(failures)} plugin(s) failed: " + "; ".join(failures)
            )
        self.stdout.write(self.style.SUCCESS(f"All {len(PLUGIN_ORDER)} plugins OK."))
