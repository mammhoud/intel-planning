"""Release paid waitlist holds whose reservation window has elapsed.

Promoted waitlist seats are reserved for ``WAITLIST_HOLD_MINUTES`` (24 h by
default). When the participant does not pay in time, the seat must go back to
the next person on the list. This command is the scheduled entry point; the
same logic also runs inline when a checkout or cancellation promotes someone.

Usage::

    python manage.py expire_event_holds --dry-run
    python manage.py expire_event_holds
    python manage.py expire_event_holds --event research-symposium-2026
"""

from __future__ import annotations

from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import EventRegistration
from apps.pages.events.services import (
    WAITLIST_HOLD_MINUTES,
    expire_waitlist_holds,
)


class Command(BaseCommand):
    help = (
        "Cancel unpaid waitlist promotions whose hold elapsed and promote "
        "the next person on each waitlist."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--event",
            dest="slug",
            default="",
            help="Only process this event slug.",
        )
        parser.add_argument(
            "--hold-minutes",
            type=int,
            default=WAITLIST_HOLD_MINUTES,
            help=(
                "Fallback hold window for legacy pending rows that predate "
                f"hold_expires_at (default {WAITLIST_HOLD_MINUTES})."
            ),
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="List the registrations that would be released; change nothing.",
        )

    def handle(self, *args, **options):
        slug = (options.get("slug") or "").strip()
        hold_minutes = max(int(options.get("hold_minutes") or 0), 1)
        dry_run = bool(options.get("dry_run"))

        events = Event.objects.filter(
            status__in=["draft", "pending_review", "published"]
        ).order_by("start_date")
        if slug:
            events = events.filter(slug=slug)
            if not events.exists():
                self.stderr.write(self.style.ERROR(f"No event with slug {slug!r}."))
                return

        now = timezone.now()
        cutoff = now - timezone.timedelta(minutes=hold_minutes)

        if dry_run:
            due = (
                EventRegistration.objects.filter(
                    event__in=events,
                    status="pending",
                    total__gt=0,
                )
                .filter(
                    Q(hold_expires_at__lte=now)
                    | Q(hold_expires_at__isnull=True, updated_at__lt=cutoff)
                )
                .select_related("event", "user")
                .order_by("event__title", "created_at")
            )
            if not due:
                self.stdout.write("No expired holds.")
                return
            self.stdout.write(f"Would release {due.count()} held registration(s):")
            for reg in due:
                self.stdout.write(
                    f"  #{reg.pk} {reg.event.title} — {reg.user} "
                    f"(hold expired {reg.hold_expires_at or reg.updated_at:%Y-%m-%d %H:%M})"
                )
            return

        released = 0
        for event in events:
            count = expire_waitlist_holds(event, hold_minutes=hold_minutes)
            if count:
                released += count
                self.stdout.write(f"Released {count} hold(s) for {event.title}.")

        if released:
            self.stdout.write(
                self.style.SUCCESS(f"Released {released} expired registration hold(s).")
            )
        else:
            self.stdout.write("No expired holds.")
