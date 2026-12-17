"""Seed a realistic events calendar so /events/ is never empty on a fresh DB.

Usage::

    python manage.py seed_events          # create the demo calendar
    python manage.py seed_events --reset  # delete seeded events first

The command is idempotent: it keys on the event slug, so re-running it updates
the seeded rows instead of duplicating them.
"""

from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.events.models import Event, TicketType

DEMO_EVENTS = [
    {
        "slug": "annual-business-growth-conference",
        "title": "Annual business growth conference",
        "event_type": Event.EventType.CONFERENCE,
        "days": 21,
        "location": "Waterfront Hall · Stockholm",
        "description": (
            "One day, one track: how regional businesses are finding growth while "
            "costs rise and buyers get more cautious."
        ),
        "body": (
            "<p>Nine sessions across market entry, pricing, partnerships and hiring, "
            "with the closing panel on what actually moved revenue this year.</p>"
            "<h2>What you leave with</h2><ul><li>A written growth plan for the next two quarters</li>"
            "<li>Introductions from the afternoon roundtables</li>"
            "<li>The full session notes and slides</li></ul>"
        ),
        "capacity": 220,
        "tickets": [
            {"name": "Early bird", "price": Decimal("420.00"), "capacity": 60},
            {"name": "Standard", "price": Decimal("520.00"), "capacity": 160},
        ],
    },
    {
        "slug": "leading-through-uncertainty",
        "title": "Leading through uncertainty: a working webinar",
        "event_type": Event.EventType.WEBINAR,
        "days": 6,
        "location": "",
        "description": (
            "A 60-minute webinar on the decisions that hold up when the forecast "
            "stops being reliable — with two operators answering live questions."
        ),
        "body": (
            "<p>No slides for the first twenty minutes: we start from three real "
            "decisions sent in by registrants and work them through on camera.</p>"
            "<h2>Format</h2><p>60 minutes, recorded, questions taken live and by "
            "email beforehand.</p>"
        ),
        "capacity": None,
        "tickets": [],
    },
    {
        "slug": "founders-roundtable",
        "title": "Founders' roundtable: pricing in a soft market",
        "event_type": Event.EventType.MEETUP,
        "days": 34,
        "location": "Norrsken House · Stockholm",
        "description": (
            "Twelve founders, one table, one question: how to hold price when "
            "everyone around you is discounting."
        ),
        "body": "<p>Doors at 17:30, discussion from 18:00, dinner after. Chatham House rules.</p>",
        "capacity": 40,
        "tickets": [{"name": "Free entry", "price": Decimal("0.00"), "capacity": 40}],
    },
    {
        "slug": "customer-experience-masterclass",
        "title": "Customer experience masterclass",
        "event_type": Event.EventType.WORKSHOP,
        "days": 45,
        "location": "Custom Platforms Studio · Stockholm",
        "description": (
            "A hands-on day mapping the customer journey end to end, then cutting "
            "the steps that only exist because of internal politics."
        ),
        "body": (
            "<p>We map one real journey per team, score every handover, and leave "
            "with a shortened version to test next month.</p>"
            "<h2>Bring</h2><p>The journey you are least proud of.</p>"
        ),
        "capacity": 24,
        "tickets": [
            {"name": "Standard", "price": Decimal("290.00"), "capacity": 18},
            {"name": "Team (3 seats)", "price": Decimal("750.00"), "capacity": 2},
        ],
    },
    {
        "slug": "business-awards-night",
        "title": "Business awards night",
        "event_type": Event.EventType.CONFERENCE,
        "days": 62,
        "location": "Grand Hôtel · Stockholm",
        "description": (
            "The awards evening that closes the season: eight categories, the "
            "champion cup, and the medals for everyone who made the shortlist."
        ),
        "body": (
            "<p>Reception at 18:00, dinner at 19:00, awards from 21:00. Dress code "
            "is business formal.</p>"
            "<h2>The categories</h2><p>Growth, customer experience, sustainability, "
            "employer brand, partnership, innovation, community and the judges' "
            "choice.</p>"
        ),
        "capacity": 320,
        "tickets": [
            {"name": "Table of eight", "price": Decimal("980.00"), "capacity": 30},
            {"name": "Single seat", "price": Decimal("140.00"), "capacity": 80},
        ],
    },
    {
        "slug": "market-entry-clinic",
        "title": "Market entry clinic",
        "event_type": Event.EventType.SEMINAR,
        "days": -12,
        "location": "Online",
        "description": (
            "A recorded clinic on entering the Gulf and Levant: localisation, "
            "pricing, partner selection and the first ninety days."
        ),
        "body": "<p>The recording and the market-entry checklist are shared with registrants.</p>",
        "capacity": None,
        "tickets": [],
    },
]


class Command(BaseCommand):
    help = "Seed the demo events calendar (idempotent, keyed on slug)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete the seeded events before recreating them.",
        )

    def handle(self, *args, **options):
        slugs = [item["slug"] for item in DEMO_EVENTS]
        if options["reset"]:
            deleted, _ = Event.objects.filter(slug__in=slugs).delete()
            self.stdout.write(f"Deleted {deleted} seeded object(s).")

        now = timezone.now()
        created = updated = 0
        for item in DEMO_EVENTS:
            start = (now + timedelta(days=item["days"])).replace(
                hour=9, minute=0, second=0, microsecond=0
            )
            end = start + timedelta(hours=3)
            event, was_created = Event.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "title": item["title"],
                    "description": item["description"],
                    "body": item["body"],
                    "event_type": item["event_type"],
                    "start_date": start,
                    "end_date": end,
                    "timezone": "Europe/Stockholm",
                    "location": item["location"],
                    "capacity": item["capacity"],
                    "is_free": all(t["price"] <= 0 for t in item["tickets"]),
                    "status": Event.EventStatus.PUBLISHED,
                    "is_visible": True,
                    "is_active": True,
                },
            )
            for index, ticket in enumerate(item["tickets"]):
                TicketType.objects.update_or_create(
                    event=event,
                    name=ticket["name"],
                    defaults={
                        "price": ticket["price"],
                        "capacity": ticket.get("capacity"),
                        "currency": "EUR",
                        "sort_order": index,
                        "is_active": True,
                    },
                )
            if was_created:
                created += 1
            else:
                updated += 1
        self.stdout.write(
            self.style.SUCCESS(f"Seeded events: {created} created, {updated} updated.")
        )
