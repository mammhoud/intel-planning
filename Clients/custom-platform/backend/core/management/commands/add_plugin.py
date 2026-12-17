"""``add_plugin`` — scaffold a new product plugin with confirmations.

Creates the standard plugin package (``apps.py`` with a pinned label,
``site.py`` with the django-fusion ``Application``/``Module``/``ModelViewset``
imports, ``models.py``, ``views.py``, ``permissions.py``, templates), then —
each step behind an explicit y/N confirmation — registers it in
``INSTALLED_APPS`` and in the single catalogue
(``core.catalogue.PLUGINS``).

Usage::

    python manage.py add_plugin shop --title Shop --capabilities "cart,orders"
    python manage.py add_plugin shop --no-input     # accept every default
    python manage.py add_plugin shop --dry-run      # print, write nothing

After scaffolding it prints the follow-up commands (makemigrations /
migrate / plugins_check).
"""

from __future__ import annotations

import re
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

BACKEND_ROOT = Path(__file__).resolve().parents[3]  # …/backend
PLUGINS_ROOT = BACKEND_ROOT / "plugins"
SETTINGS_PATH = BACKEND_ROOT / "settings.py"
CATALOGUE_PATH = BACKEND_ROOT / "core" / "catalogue.py"


class Command(BaseCommand):
    help = "Scaffold a new product plugin (package + INSTALLED_APPS + catalogue)."

    def add_arguments(self, parser) -> None:
        parser.add_argument("name", help="plugin name, e.g. shop (lowercase, no dashes)")
        parser.add_argument("--title", default=None, help="human title (default: name)")
        parser.add_argument(
            "--capabilities",
            default="",
            help="comma-separated capability strings for the fusion registry",
        )
        parser.add_argument(
            "--no-input",
            action="store_true",
            dest="no_input",
            help="accept all defaults without prompting",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="print what would be written/changed, write nothing",
        )

    # ── prompt helper ──────────────────────────────────────────────────
    def confirm(self, question: str, default: bool, *, no_input: bool) -> bool:
        if no_input:
            return default
        suffix = "[Y/n]" if default else "[y/N]"
        answer = input(f"{question} {suffix} ").strip().lower()
        if not answer:
            return default
        return answer in {"y", "yes"}

    def handle(self, *args, **options):
        name = options["name"].strip().lower()
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise CommandError(f"Invalid plugin name {name!r} — use lowercase identifiers.")
        if name in {"core", "workers"}:
            raise CommandError(f"{name!r} is reserved.")
        if (PLUGINS_ROOT / name).exists():
            raise CommandError(f"plugins/{name} already exists.")

        title = options["title"] or name.replace("_", " ").title()
        capabilities = tuple(
            cap.strip() for cap in options["capabilities"].split(",") if cap.strip()
        )
        no_input = options["no_input"]
        dry = options["dry_run"]

        class_name = "Plugins" + "".join(part.capitalize() for part in name.split("_"))
        files = self._scaffold_files(name, title, class_name)

        for rel in files:
            self.stdout.write(f"  {'would write' if dry else 'write'}: plugins/{rel}")

        if not self.confirm(
            f"Create {len(files)} files under plugins/{name}/?", True, no_input=no_input
        ):
            raise CommandError("Aborted — no files written.")
        if not dry:
            for rel, content in files.items():
                target = PLUGINS_ROOT / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")

        # ── INSTALLED_APPS ─────────────────────────────────────────────
        settings_text = SETTINGS_PATH.read_text(encoding="utf-8")
        entry = f'    "plugins.{name}",'
        if f'"plugins.{name}"' in settings_text:
            self.stdout.write("INSTALLED_APPS already lists this plugin — skipping.")
        elif not self.confirm(
            f"Add {entry.strip()} to INSTALLED_APPS in settings.py?",
            True,
            no_input=no_input,
        ):
            self.stdout.write("Skipped — remember to add it manually.")
        else:
            anchor = '    "plugins.portfolio",'
            if anchor not in settings_text:
                anchor = '    "core",'
            settings_text = settings_text.replace(anchor, anchor + "\n" + entry, 1)
            if not dry:
                SETTINGS_PATH.write_text(settings_text, encoding="utf-8")
            self.stdout.write(self.style.SUCCESS("INSTALLED_APPS updated."))

        # ── catalogue ──────────────────────────────────────────────────
        catalogue_text = CATALOGUE_PATH.read_text(encoding="utf-8")
        if f'"{name}": PluginEntry(' in catalogue_text:
            self.stdout.write("Catalogue already lists this plugin — skipping.")
        elif not self.confirm(
            "Register the plugin in core.catalogue.PLUGINS?",
            True,
            no_input=no_input,
        ):
            self.stdout.write("Skipped — add the PluginEntry manually (see docs).")
        else:
            match = re.search(r"\n\}\n\n\ndef enabled_plugins", catalogue_text)
            if not match:
                raise CommandError(
                    "Could not locate the PLUGINS dict terminator in catalogue.py — "
                    "add the PluginEntry manually."
                )
            cap_repr = "frozenset({" + ", ".join(repr(c) for c in capabilities) + "})"
            entry_block = (
                f'    "{name}": PluginEntry(\n'
                f'        name="{name}",\n'
                f'        title=_({title!r}),\n'
                f'        icon="extension",\n'
                f'        app_label="{name}",\n'
                f'        app_config="plugins.{name}.apps.{class_name}Config",\n'
                f'        site_module="plugins.{name}.site",\n'
                f'        application_attr="{name}_application",\n'
                f'        url_prefix="{name}",\n'
                f"        capabilities={cap_repr},\n"
                f'        description=_({f"{title} plugin."!r}),\n'
                f"    ),\n"
            )
            head = catalogue_text[: match.start()]
            # Terminate the previous entry with a comma if it lacks one.
            head = re.sub(r"    \)(?!,)\n$", "    ),\n", head)
            catalogue_text = head + entry_block.rstrip("\n") + catalogue_text[
                match.start():
            ]
            if not dry:
                CATALOGUE_PATH.write_text(catalogue_text, encoding="utf-8")
            self.stdout.write(self.style.SUCCESS("Catalogue updated."))

        self.stdout.write(self.style.SUCCESS(f"\nPlugin {name!r} scaffolded. Next:"))
        self.stdout.write(f"  1. python manage.py makemigrations {name}")
        self.stdout.write("  2. python manage.py migrate")
        self.stdout.write("  3. python manage.py plugins_check")

    # ── file contents ──────────────────────────────────────────────────
    def _scaffold_files(
        self, name: str, title: str, class_name: str
    ) -> dict[str, str]:
        return {
            f"{name}/__init__.py": (
                f'"""{title} plugin — scaffolded by ``manage.py add_plugin``."""\n'
            ),
            f"{name}/apps.py": (
                f'"""AppConfig for the {name} plugin — label pinned."""\n\n'
                "from django.apps import AppConfig\n"
                "from django.utils.translation import gettext_lazy as _\n\n\n"
                f"class {class_name}Config(AppConfig):\n"
                f'    """{title} plugin — the label pins its permission codenames."""\n\n'
                '    default_auto_field = "django.db.models.BigAutoField"\n'
                f'    name = "plugins.{name}"\n'
                f'    label = "{name}"\n'
                f"    verbose_name = _({title!r})\n"
            ),
            f"{name}/models.py": (
                f'"""Models for the {title} plugin."""\n\n'
                "from __future__ import annotations\n\n"
                "from django.db import models\n\n\n"
                f"# Declare models here, then: manage.py makemigrations {name}\n"
            ),
            f"{name}/views.py": (
                f'"""Views for the {title} plugin."""\n\n'
                "from django.shortcuts import render\n\n\n"
                "def index(request):\n"
                f'    """Public landing view for the {name} plugin."""\n'
                f'    return render(request, "{name}/index.html", {{}})\n'
            ),
            f"{name}/permissions.py": (
                f'"""Permission shortcuts for the {title} plugin.\n\n'
                "Every helper delegates to core.permissions.can — the\n"
                "single checker. Declare new actions in ACTION_PERMISSIONS there.\n"
                '"""\n\n'
                "from __future__ import annotations\n\n"
                "from core.permissions import can\n"
            ),
            f"{name}/site.py": self._site_py(name, title, class_name),
            f"{name}/templates/{name}/index.html": (
                '{% extends "pages/base.html" %}\n'
                "{% load i18n %}\n"
                f"{{% block title %}}{title}{{% endblock %}}\n"
                "{% block content %}\n"
                '  <section class="container-fusion" style="padding-block:4rem;">\n'
                f"    <h1>{title}</h1>\n"
                f"    <p>Scaffolded by <code>manage.py add_plugin {name}</code>.</p>\n"
                "  </section>\n"
                "{% endblock %}\n"
            ),
        }

    @staticmethod
    def _site_py(name: str, title: str, class_name: str) -> str:
        return (
            f'"""{title} plugin routing — django-fusion Application/Viewset.\n\n'
            "Mounted through core.catalogue.build_module() at\n"
            f"    /components/{name}/\n"
            '"""\n\n'
            "from __future__ import annotations\n\n"
            "from django.utils.translation import gettext_lazy as _\n"
            "from django_fusion.routes.core.base import menu_path\n"
            "from django_fusion.routes.core.sites import Application, Module\n"
            "from django_fusion.routes.models.crud import ModelViewset\n\n"
            "from . import views\n\n\n"
            f"class {class_name}Application(Application):\n"
            f"    title = _({title!r})\n"
            '    icon = "extension"\n'
            f'    app_name = "{name}"\n\n'
            "    urlpatterns = [\n"
            f'        menu_path(\n'
            f'            "", views.index, name="index", icon="extension", title=_({title!r})\n'
            f"        ),\n"
            "    ]\n\n\n"
            f"{name}_application = {class_name}Application()\n\n"
            f"{name}_module = Module(\n"
            f'    title=_({title!r}), icon="extension", viewsets=[{name}_application]\n'
            ")\n"
        )
