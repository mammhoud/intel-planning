"""Registration rules — capacity, waitlist, double-registration, money, mail."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import EventRegistration, RegistrationAttendee, TicketType
from apps.pages.events.services import (
    RegistrationError,
    active_registration_for,
    cancel,
    confirm,
    price_for,
    register,
    registrations_for,
)

User = get_user_model()


def make_user(n: int):
    return User.objects.create_user(
        username=f"participant{n}", email=f"p{n}@example.org", password="x"
    )


def make_event(**kwargs):
    # ``Event.save()`` derives visibility from status; these rules run against
    # a live event, so the fixture publishes it.
    defaults = {
        "title": "Research Symposium",
        "is_active": True,
        "status": "published",
        "location": "Hall A",
    }
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


def make_ticket(event, **kwargs):
    defaults = {"name": "Standard", "price": Decimal("50.00"), "currency": "USD"}
    defaults.update(kwargs)
    return TicketType.objects.create(event=event, **defaults)


class FreeRegistrationTest(TestCase):
    def test_free_event_confirms_immediately(self):
        user, event = make_user(1), make_event()

        reg = register(user=user, event=event, quantity=2)

        self.assertEqual(reg.status, "confirmed")
        self.assertIsNotNone(reg.confirmed_at)
        self.assertEqual(reg.total, Decimal("0.00"))
        self.assertEqual(reg.attendees.count(), 1)  # fallback: the account holder
        self.assertEqual(reg.attendees.first().email, user.email)

    def test_confirmation_email_sent_exactly_once(self):
        user, event = make_user(1), make_event(title="Open Day")

        reg = register(user=user, event=event)
        confirm(reg)  # replay must not re-send

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Registration confirmed", mail.outbox[0].subject)
        self.assertIn("Open Day", mail.outbox[0].body)

    def test_explicit_attendees_are_capped_by_quantity(self):
        user, event = make_user(1), make_event()
        attendees = [
            {"first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.org"},
            {"first_name": "Alan", "last_name": "Turing", "email": "alan@example.org"},
            {"first_name": "Extra", "last_name": "Person", "email": "x@example.org"},
        ]

        reg = register(user=user, event=event, quantity=2, attendees=attendees)

        self.assertEqual(reg.attendees.count(), 2)
        names = [a.first_name for a in reg.attendees.all()]
        self.assertEqual(names, ["Ada", "Alan"])


class PaidRegistrationTest(TestCase):
    def setUp(self):
        self.user = make_user(2)
        self.event = make_event()
        self.ticket = make_ticket(self.event, price=Decimal("50.00"))

    def test_paid_registration_starts_pending_with_price_snapshot(self):
        reg = register(user=self.user, event=self.event, ticket=self.ticket, quantity=2)

        self.assertEqual(reg.status, "pending")
        self.assertEqual(reg.unit_price, Decimal("50.00"))
        self.assertEqual(reg.total, Decimal("100.00"))
        self.assertEqual(reg.currency, "USD")

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_completed_payment_confirms_via_signal(self):
        from apps.payments.services import mark_completed, start_transaction

        reg = register(user=self.user, event=self.event, ticket=self.ticket)
        transaction, _intent = start_transaction(
            provider="stripe",
            amount=reg.total,
            currency=reg.currency,
            target=reg,
        )

        mark_completed(transaction, payment_method="stripe")

        reg.refresh_from_db()
        self.assertEqual(reg.status, "confirmed")
        self.assertIsNotNone(reg.confirmed_at)

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_failed_payment_releases_the_seat(self):
        from apps.payments.services import mark_failed, start_transaction

        reg = register(user=self.user, event=self.event, ticket=self.ticket)
        transaction, _intent = start_transaction(
            provider="stripe", amount=reg.total, currency=reg.currency, target=reg
        )

        mark_failed(transaction, "Card declined.")

        reg.refresh_from_db()
        self.assertEqual(reg.status, "cancelled")

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_completed_payment_webhook_replay_does_not_double_confirm(self):
        from apps.payments.services import mark_completed, start_transaction

        reg = register(user=self.user, event=self.event, ticket=self.ticket)
        transaction, _intent = start_transaction(
            provider="stripe", amount=reg.total, currency=reg.currency, target=reg
        )

        mark_completed(transaction, payment_method="stripe")
        mails_after_first = len(mail.outbox)
        mark_completed(transaction, payment_method="stripe")  # replayed webhook

        reg.refresh_from_db()
        self.assertEqual(reg.status, "confirmed")
        self.assertEqual(len(mail.outbox), mails_after_first)


class CapacityAndWaitlistTest(TestCase):
    def test_last_seat_holds_then_next_is_waitlisted(self):
        event = make_event()
        ticket = make_ticket(event, price=Decimal("10.00"), capacity=2)

        first = register(user=make_user(1), event=event, ticket=ticket)
        second = register(user=make_user(2), event=event, ticket=ticket)
        third = register(user=make_user(3), event=event, ticket=ticket)

        self.assertEqual(first.status, "pending")
        self.assertEqual(second.status, "pending")
        self.assertEqual(third.status, "waitlisted")
        self.assertEqual(ticket.seats_remaining, 0)

    def test_oversized_order_goes_to_waitlist_not_partial(self):
        event = make_event()
        ticket = make_ticket(event, price=Decimal("10.00"), capacity=2)

        reg = register(user=make_user(1), event=event, ticket=ticket, quantity=3)

        self.assertEqual(reg.status, "waitlisted")
        # The two real seats stay unsold for smaller orders.
        self.assertEqual(ticket.seats_remaining, 2)

    def test_cancelling_releases_the_seat(self):
        event = make_event()
        ticket = make_ticket(event, price=Decimal("10.00"), capacity=1)

        held = register(user=make_user(1), event=event, ticket=ticket)
        self.assertEqual(ticket.seats_remaining, 0)

        cancel(held)
        self.assertEqual(ticket.seats_remaining, 1)

        next_in = register(user=make_user(2), event=event, ticket=ticket)
        self.assertEqual(next_in.status, "pending")

    def test_waitlisted_registration_does_not_hold_a_seat(self):
        event = make_event()
        ticket = make_ticket(event, price=Decimal("10.00"), capacity=1)

        register(user=make_user(1), event=event, ticket=ticket)
        waitlisted = register(user=make_user(2), event=event, ticket=ticket)

        self.assertEqual(waitlisted.status, "waitlisted")
        self.assertEqual(ticket.seats_taken, 1)


class DoubleRegistrationTest(TestCase):
    def test_second_registration_for_same_event_is_rejected(self):
        user, event = make_user(1), make_event()
        ticket = make_ticket(event, price=Decimal("10.00"))
        register(user=user, event=event, ticket=ticket)

        with self.assertRaises(RegistrationError) as ctx:
            register(user=user, event=event, ticket=ticket)
        self.assertEqual(ctx.exception.code, "already_registered")

    def test_cancelled_registration_frees_the_user_to_retry(self):
        user, event = make_user(1), make_event()
        ticket = make_ticket(event, price=Decimal("10.00"))
        first = register(user=user, event=event, ticket=ticket)

        cancel(first)
        retry = register(user=user, event=event, ticket=ticket)

        self.assertNotEqual(retry.pk, first.pk)
        self.assertEqual(retry.status, "pending")
        self.assertIsNotNone(active_registration_for(user, event))

    def test_anonymous_registration_is_rejected(self):
        from django.contrib.auth.models import AnonymousUser

        with self.assertRaises(RegistrationError) as ctx:
            register(user=AnonymousUser(), event=make_event())
        self.assertEqual(ctx.exception.code, "auth_required")


class SalesWindowTest(TestCase):
    def test_sales_closed_after_deadline(self):
        user, event = make_user(1), make_event()
        ticket = make_ticket(
            event,
            price=Decimal("10.00"),
            sales_end=timezone.now() - timedelta(days=1),
        )

        with self.assertRaises(RegistrationError) as ctx:
            register(user=user, event=event, ticket=ticket)
        self.assertEqual(ctx.exception.code, "sales_closed")

    def test_sales_not_yet_open(self):
        user, event = make_user(1), make_event()
        ticket = make_ticket(
            event,
            price=Decimal("10.00"),
            sales_start=timezone.now() + timedelta(days=1),
        )

        with self.assertRaises(RegistrationError) as ctx:
            register(user=user, event=event, ticket=ticket)
        self.assertEqual(ctx.exception.code, "sales_closed")

    def test_inactive_event_rejects_registration(self):
        # A cancelled event is inactive; a published one can never be inactive
        # because save() derives both flags from status.
        user, event = make_user(1), make_event(status="cancelled")

        with self.assertRaises(RegistrationError) as ctx:
            register(user=user, event=event)
        self.assertEqual(ctx.exception.code, "event_closed")


class PriceAuthorityTest(TestCase):
    def test_price_computed_from_ticket_not_request(self):
        event = make_event()
        ticket = make_ticket(event, price=Decimal("50.00"))

        unit, total, currency = price_for(ticket, 3)

        self.assertEqual(unit, Decimal("50.00"))
        self.assertEqual(total, Decimal("150.00"))
        self.assertEqual(currency, "USD")

    def test_invalid_quantities_are_rejected(self):
        for bad in (0, -1, 11, True, "2", 2.5):
            with self.assertRaises(RegistrationError) as ctx:
                price_for(None, bad)
            self.assertEqual(ctx.exception.code, "invalid_quantity", msg=repr(bad))


class RegistrationsListingTest(TestCase):
    def test_upcoming_and_past_split_is_per_user(self):
        now = timezone.now()
        alice, bob = make_user(1), make_user(2)
        upcoming_event = make_event(title="Next Week", start_date=now + timedelta(days=7))
        past_event = make_event(
            title="Last Month",
            start_date=now - timedelta(days=30),
            end_date=now - timedelta(days=29),
        )

        register(user=alice, event=upcoming_event)
        register(user=alice, event=past_event)
        register(user=bob, event=upcoming_event)

        alice_up, alice_past = registrations_for(alice)
        bob_up, bob_past = registrations_for(bob)

        self.assertEqual(len(alice_up), 1)
        self.assertEqual(len(alice_past), 1)
        self.assertEqual(alice_up[0].event.title, "Next Week")
        # Bob sees only his own row — no cross-user leakage.
        self.assertEqual([r.user_id for r in bob_up], [bob.pk])
        self.assertEqual(bob_past, [])

    def test_cancelled_registrations_move_to_past(self):
        now = timezone.now()
        user = make_user(1)
        event = make_event(start_date=now + timedelta(days=3))
        reg = register(user=user, event=event)

        cancel(reg, "Changed of plans.")
        upcoming, past = registrations_for(user)

        self.assertEqual(upcoming, [])
        self.assertEqual(len(past), 1)
        self.assertEqual(past[0].status, "cancelled")
