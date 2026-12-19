"""``run_unread_sweep`` — run the chat offline-email sweep on demand or via cron.

Usage::

    python manage.py run_unread_sweep
    python manage.py run_unread_sweep --older-than-minutes 10
"""

from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.chat.notifications import run_unread_sweep


class Command(BaseCommand):
    help = (
        "Run the chat offline-email sweep: mail participants about messages "
        "unread past the delay window. One email per message, deduplicated "
        "via the ChatMessage.notified flag."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--older-than-minutes",
            type=int,
            default=None,
            help=(
                "Only sweep messages older than this many minutes "
                "(default: settings.NOTIFY_DELAY_MINUTES = 5)."
            ),
        )

    def handle(self, *args, **options):
        minutes = options["older_than_minutes"]
        sent = run_unread_sweep(older_than_minutes=minutes)
        self.stdout.write(
            self.style.SUCCESS(f"Offline-email sweep completed: {sent} email(s) sent.")
        )