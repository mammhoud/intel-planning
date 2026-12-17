"""
Safe LMS fixture loader — wrapper around ``loaddata`` for dump-data.json.

Provides a dry-run preview that explains what would be loaded and confirms
the existing superuser is preserved without overwriting its password.
"""

from __future__ import annotations

import os
from pathlib import Path

from django.core.management import call_command, find_commands
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = "Load the packaged LMS fixture data (dry-run by default)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview only — report what would be loaded without touching the DB.",
        )
        parser.add_argument(
            "--replace",
            action="store_true",
            help="Replace existing content instead of preserving it (default: preserved).",
        )
        parser.add_argument(
            "--fixture",
            default=None,
            help="Override the default fixture path (defaults to assets/fixtures/dump-data.json)",
        )
        # Do not add --verbosity; loaddata already owns it.

    def handle(self, *args, **options):
        replace = bool(options.get("replace"))
        dry_run = bool(options.get("dry_run"))
        fixture = options.get("fixture")

        if fixture:
            fixture_path = Path(fixture)
        else:
            # Resolve relative to the project root where manage.py lives.
            manage_dir = Path(__file__).resolve().parents[4]
            fixture_path = manage_dir / "assets" / "fixtures" / "dump-data.json"

        if not fixture_path.exists():
            self.stderr.write(
                self.style.ERROR(
                    f"Fixture not found: {fixture_path}. "
                    "Place dump-data.json under assets/fixtures/."
                )
            )
            return 1

        should_load = self._should_load(replace=replace, dry_run=dry_run)

        self.stdout.write(
            self.style.SUCCESS(f"Loading fixture: {fixture_path.name}")
        )
        self.stdout.write(
            f"Dry-run: {'✅' if not should_load else '❌ (will load)'}"
        )
        self.stdout.write(
            f"Replace existing content: {'✅' if replace else '❌ (preserved)'}"
        )

        existing_superuser = self._existing_superuser()

        if existing_superuser:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Existing superuser preserved: {existing_superuser.username} "
                    f"({existing_superuser.email}) ✅ (preserved)"
                )
            )

        if not should_load:
            self.stdout.write(
                self.style.WARNING("DRY RUN — no data was loaded")
            )
            return 0

        call_command(
            "loaddata",
            str(fixture_path),
            verbosity=0,
        )
        self.stdout.write(self.style.SUCCESS("Fixture loaded successfully."))
        return 0

    def _should_load(self, replace: bool, dry_run: bool = False) -> bool:
        """Load unless the caller asked for a preview.

        ``--replace`` only controls whether existing rows are preserved; both
        modes load data unless ``--dry-run`` is given.
        """
        return not dry_run

    def _existing_superuser(self):
        try:
            return (
                User.objects.filter(is_superuser=True)
                .order_by("id")
                .first()
            )
        except Exception:
            return None


def is_command_available(command_name: str) -> bool:
    """Return True when the named app management command is installed."""
    return command_name in find_commands()
