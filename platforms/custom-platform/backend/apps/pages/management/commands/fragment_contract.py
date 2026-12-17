"""Print and validate the page fragment contract.

The contract (``apps.handlers.fragments``) declares every page fragment this
site serves — its endpoint, swap options, URL args and guaranteed context
keys. This command is the human/CI surface for it:

    python manage.py fragment_contract            # readable summary
    python manage.py fragment_contract --json     # machine payload (same as
                                                  # GET /apis/fragments/)
    python manage.py fragment_contract --check    # exit 1 on drift

``--check`` reports missing templates, duplicate contract names and detail
fragments that forgot to declare their URL args — the drift that would show up
as a broken HTMX swap rather than a test failure.
"""

from __future__ import annotations

import json

from django.core.management.base import BaseCommand

from apps.handlers.fragments import (
    BASE_CONTEXT_KEYS,
    FRAGMENTS,
    configured_options,
    contract_payload,
    contract_problems,
)


class Command(BaseCommand):
    help = "Print and validate the HTMX fragment contract (options, args, context)."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--json",
            action="store_true",
            help="Emit the raw contract payload (same as GET /apis/fragments/).",
        )
        parser.add_argument(
            "--check",
            action="store_true",
            help="Exit non-zero when the contract drifts from the template tree.",
        )

    def handle(self, *args, **options) -> None:
        if options["json"]:
            self.stdout.write(json.dumps(contract_payload(), indent=2, default=str))
        elif not options["check"]:
            self._print_summary()

        problems = contract_problems()
        if options["check"]:
            if problems:
                for problem in problems:
                    self.stderr.write(self.style.ERROR(f"✗ {problem}"))
                raise SystemExit(1)
            self.stdout.write(
                self.style.SUCCESS(f"✅ fragment contract OK ({len(FRAGMENTS)} fragments)")
            )

    def _print_summary(self) -> None:
        options = configured_options()
        self.stdout.write(self.style.MIGRATE_HEADING("Fragment contract"))
        self.stdout.write(
            f"  target={options.get('target')} swap={options.get('swap')} "
            f"push_url={options.get('push_url')} sse={options.get('sse')}"
        )
        self.stdout.write("")
        self.stdout.write(f"  {'name':<16} {'model':<16} {'endpoint':<34} args")
        for spec in FRAGMENTS:
            endpoint = spec.endpoint_for(spec.slug)
            args = ",".join(spec.args) or "-"
            self.stdout.write(f"  {spec.name:<16} {spec.model:<16} {endpoint:<34} {args}")
        self.stdout.write("")
        self.stdout.write("  base context: " + ", ".join(BASE_CONTEXT_KEYS))
        extras = [
            f"{spec.name}: {'/'.join(spec.context_extra)}"
            for spec in FRAGMENTS
            if spec.context_extra
        ]
        if extras:
            self.stdout.write("  page extras:")
            for extra in extras:
                self.stdout.write(f"    {extra}")
