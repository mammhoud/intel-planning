"""Send every newsletter campaign whose schedule is due.

Intended to run on the task schedule (cron / broker beat), not per request::

    python manage.py send_scheduled_newsletters
    python manage.py send_scheduled_newsletters --dry-run

``IMMEDIATE`` campaigns send as soon as they exist, ``SCHEDULED`` ones once
their date passes, and ``REUSE`` follows the campaign it points at. Drafts are
never sent, and an already-sent campaign is never re-sent.
"""

from __future__ import annotations

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Send newsletter campaigns whose schedule is due."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="List the due campaigns without sending.",
        )

    def handle(self, *args, **options) -> None:
        from apps.content.models.newsletter import NewsletterCampaign
        from apps.content.services.newsletter import send_due_campaigns

        if options["dry_run"]:
            from django.utils import timezone

            now = timezone.now()
            due = [
                campaign.pk
                for campaign in NewsletterCampaign.objects.filter(
                    sent_date__isnull=True
                ).exclude(schedule_type=NewsletterCampaign.DRAFT)
                if campaign.schedule_type == NewsletterCampaign.IMMEDIATE
                or (
                    campaign.resolve_scheduled_at()
                    and campaign.resolve_scheduled_at() <= now
                )
            ]
            self.stdout.write(f"Due campaigns: {due}")
            return

        result = send_due_campaigns()
        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Sent {result['sent']} message(s) across "
                f"{len(result['campaigns'])} campaign(s)."
            )
        )
