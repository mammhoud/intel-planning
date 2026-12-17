"""Drop the legacy ``lms_*`` tables left by the removed course product.

The LMS app itself was deleted from the tree; on databases created before
that removal the physical tables still exist. This command is deliberately
explicit: it previews by default and only drops when ``--confirm`` is passed.

Usage::

    python manage.py drop_lms_tables --dry-run
    python manage.py drop_lms_tables --confirm

Before running it against production: take a database backup, confirm the
LMS app is not installed (the command refuses otherwise), and run
``--dry-run`` first to capture the table list in the change record.
"""

from __future__ import annotations

import re

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from django.db.migrations.recorder import MigrationRecorder

#: Only identifiers produced by this project's LMS app are ever dropped.
LMS_TABLE_RE = re.compile(r"^lms_[a-z0-9_]+$")


class Command(BaseCommand):
    help = (
        "List and optionally drop the legacy lms_* tables. Dry-run unless "
        "--confirm is passed."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--confirm",
            action="store_true",
            help="Actually drop the tables and delete the learning migration records.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Print the plan and change nothing (the default).",
        )
        parser.add_argument(
            "--keep-migration-records",
            action="store_true",
            help="Drop tables but leave the django_migrations rows for 'learning'.",
        )

    def handle(self, *args, **options):
        if apps.is_installed("apps.learning"):
            raise CommandError(
                "apps.learning is still installed; refusing to drop its tables."
            )

        tables = sorted(
            name
            for name in connection.introspection.table_names()
            if name.startswith("lms_")
        )
        unsafe = [name for name in tables if not LMS_TABLE_RE.match(name)]
        if unsafe:
            raise CommandError(
                "Refusing to continue: unexpected table names matched the "
                f"lms_ prefix but are not drop-safe: {unsafe}"
            )

        if not tables:
            self.stdout.write("No lms_* tables in this database; nothing to drop.")
            return

        self.stdout.write(f"Found {len(tables)} legacy LMS table(s):")
        for name in tables:
            self.stdout.write(f"  - {name}")

        dry_run = bool(options.get("dry_run")) or not options.get("confirm")
        if dry_run:
            reason = (
                "dry run requested"
                if options.get("dry_run")
                else "no --confirm flag"
            )
            self.stdout.write(
                self.style.WARNING(
                    f"Nothing changed ({reason}). Re-run with --confirm to drop."
                )
            )
            return

        dropped = 0
        with connection.cursor() as cursor:
            for name in tables:
                cursor.execute(
                    f"DROP TABLE IF EXISTS {connection.ops.quote_name(name)}"
                )
                dropped += 1

        if not options.get("keep_migration_records"):
            MigrationRecorder(connection).migration_qs.filter(app="learning").delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Dropped {dropped} LMS table(s) and cleared the learning "
                "migration records."
            )
        )
