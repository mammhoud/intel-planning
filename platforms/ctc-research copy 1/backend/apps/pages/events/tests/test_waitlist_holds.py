"""Paid waitlist promotion gets a real 24-hour hold, and expiry releases it."""

from __future__ import annotations

import io
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import TicketType
from apps.pages.events.services import (
    cancel,
    expire_due_holds,
    promote_waitlist,
    register,
)

User = get_user_model()


def make_user(n: int):
    return User.objects.create_user(
        username=f"holder{n}", email=f"h{n}@example.org", password="x"
    )


def make_event(**kwargs):
    # ``Event.save()`` derives is_visible from status, so a draft event is
    # intentionally not registrable; these rules apply to a live event.
    defaults = {
        "title": "Held Seat Symposium",
        "is_active": True,
        "status": "published",
    }
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


def make_ticket(event, **kwargs):
    defaults = {"name": "Standard", "price": Decimal("40.00"), "currency": "USD"}
    defaults.update(kwargs)
    return TicketType.objects.create(event=event, **defaults)


class PaidWaitlistHoldTest(TestCase):
    def setUp(self):
        self.event = make_event()
        self.ticket = make_ticket(self.event, capacity=1)
        self.holder = register(user=make_user(1), event=self.event, ticket=self.ticket)
        self.waiting = register(user=make_user(2), event=self.event, ticket=self.ticket)
        self.assertEqual(self.waiting.status, "waitlisted")

    def _promote(self):
        cancel(self.holder)
        promoted = promote_waitlist(self.event)
        self.waiting.refresh_from_db()
        self.assertEqual([reg.pk for reg in promoted], [self.waiting.pk])
        return self.waiting

    def test_promotion_sets_a_24_hour_hold(self):
        promoted = self._promote()

        self.assertEqual(promoted.status, "pending")
        self.assertIsNotNone(promoted.hold_expires_at)
        remaining = promoted.hold_expires_at - timezone.now()
        # Allow a little clock drift while asserting the 24-hour window.
        self.assertGreater(remaining, timedelta(hours=23, minutes=55))
        self.assertLessEqual(remaining, timedelta(hours=24, minutes=1))

    def test_expired_hold_is_cancelled_and_seat_released(self):
        promoted = self._promote()
        promoted.hold_expires_at = timezone.now() - timedelta(minutes=1)
        promoted.save(update_fields=["hold_expires_at"])

        released = expire_due_holds(self.event)

        self.assertEqual(released, 1)
        promoted.refresh_from_db()
        self.assertEqual(promoted.status, "cancelled")
        self.assertIn("hold expired", promoted.failure_reason.lower())

    def test_expiry_does_not_touch_a_live_hold(self):
        promoted = self._promote()

        self.assertEqual(expire_due_holds(self.event), 0)
        promoted.refresh_from_db()
        self.assertEqual(promoted.status, "pending")

    def test_free_promotion_confirms_without_a_hold(self):
        free_event = make_event(title="Free Waitlist")
        ticket = make_ticket(free_event, price=Decimal("0.00"), capacity=1)
        first = register(user=make_user(3), event=free_event, ticket=ticket)
        second = register(user=make_user(4), event=free_event, ticket=ticket)
        self.assertEqual(second.status, "waitlisted")

        cancel(first)
        promote_waitlist(free_event)

        second.refresh_from_db()
        self.assertEqual(second.status, "confirmed")
        self.assertIsNone(second.hold_expires_at)


class ExpireEventHoldsCommandTest(TestCase):
    def setUp(self):
        self.event = make_event(title="Command Event")
        self.ticket = make_ticket(self.event, capacity=1)
        holder = register(user=make_user(1), event=self.event, ticket=self.ticket)
        self.waiting = register(user=make_user(2), event=self.event, ticket=self.ticket)
        cancel(holder)
        promote_waitlist(self.event)
        self.waiting.refresh_from_db()
        self.waiting.hold_expires_at = timezone.now() - timedelta(minutes=5)
        self.waiting.save(update_fields=["hold_expires_at"])

    def test_dry_run_reports_without_changing_anything(self):
        out = io.StringIO()
        call_command("expire_event_holds", "--dry-run", stdout=out)

        self.assertIn(f"#{self.waiting.pk}", out.getvalue())
        self.waiting.refresh_from_db()
        self.assertEqual(self.waiting.status, "pending")

    def test_command_releases_the_expired_hold(self):
        out = io.StringIO()
        call_command("expire_event_holds", stdout=out)

        self.waiting.refresh_from_db()
        self.assertEqual(self.waiting.status, "cancelled")
        self.assertIn("Released 1", out.getvalue())
