"""The /apis/events/ checkout surface: auth gate, price authority, cancel."""

from __future__ import annotations

import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import EventRegistration, TicketType
from apps.pages.events.services import register

User = get_user_model()


def make_user(n: int):
    return User.objects.create_user(
        username=f"buyer{n}", email=f"b{n}@example.org", password="x"
    )


def make_event(**kwargs):
    defaults = {
        "title": "Checkout Symposium",
        "is_active": True,
        "status": "published",
        "location": "Hall B",
    }
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


def make_ticket(event, **kwargs):
    defaults = {"name": "Standard", "price": Decimal("50.00"), "currency": "USD"}
    defaults.update(kwargs)
    return TicketType.objects.create(event=event, **defaults)


def checkout_url(slug: str) -> str:
    return reverse("events_api:event-checkout", kwargs={"slug": slug})


def registrations_url() -> str:
    return reverse("events_api:registrations")


def cancel_url(pk: int) -> str:
    return reverse("events_api:registration-cancel", kwargs={"pk": pk})


class CheckoutAuthGateTest(TestCase):
    def setUp(self):
        self.event = make_event()
        self.ticket = make_ticket(self.event)
        self.client = Client()

    def test_anonymous_checkout_gets_401_with_login_url(self):
        response = self.client.post(
            checkout_url(self.event.slug),
            data=json.dumps({"ticket_id": self.ticket.pk, "quantity": 1}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 401)
        payload = response.json()
        self.assertEqual(payload["code"], "auth_required")
        self.assertIn("/accounts/login/", payload["login_url"])
        self.assertEqual(EventRegistration.objects.count(), 0)

    def test_anonymous_registrations_list_gets_401(self):
        response = self.client.get(registrations_url())
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "auth_required")

    def test_anonymous_cancel_gets_401(self):
        response = self.client.post(cancel_url(1))
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "auth_required")


class FreeCheckoutTest(TestCase):
    def setUp(self):
        self.user = make_user(1)
        self.client = Client()
        self.client.force_login(self.user)
        self.event = make_event(title="Open Seminar")  # no tickets = free

    def test_free_checkout_confirms_without_payment(self):
        response = self.client.post(
            checkout_url(self.event.slug),
            data=json.dumps({"quantity": 2}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["registration"]["status"], "confirmed")
        self.assertIsNone(payload["payment"])
        self.assertEqual(payload["registration"]["total"], "0.00")


class PaidCheckoutTest(TestCase):
    def setUp(self):
        self.user = make_user(1)
        self.client = Client()
        self.client.force_login(self.user)
        self.event = make_event()
        self.ticket = make_ticket(self.event, price=Decimal("50.00"))

    def _post(self, body):
        return self.client.post(
            checkout_url(self.event.slug),
            data=json.dumps(body),
            content_type="application/json",
        )

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_mock_mode_completes_the_payment_immediately(self):
        response = self._post({"ticket_id": self.ticket.pk, "quantity": 2, "provider": "stripe"})

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["registration"]["status"], "confirmed")
        self.assertIsNone(payload["payment"])

    @override_settings(STRIPE_SECRET_KEY="", PAYMENTS_MOCK_MODE=False)
    def test_unconfigured_provider_503_and_releases_the_registration(self):
        response = self._post({"ticket_id": self.ticket.pk, "provider": "stripe"})

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["code"], "not_configured")
        # The seat must not stay held by a registration the user cannot pay for.
        self.assertFalse(
            EventRegistration.objects.filter(
                user=self.user, event=self.event, status__in=["pending", "confirmed", "waitlisted"]
            ).exists()
        )

        # A retry gets the same honest answer — not a stale already-registered.
        retry = self._post({"ticket_id": self.ticket.pk, "provider": "stripe"})
        self.assertEqual(retry.status_code, 503)
        self.assertEqual(retry.json()["code"], "not_configured")

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_client_supplied_amounts_are_ignored(self):
        response = self._post(
            {
                "ticket_id": self.ticket.pk,
                "quantity": 2,
                "provider": "stripe",
                "amount": "0.00",  # hostile input
                "total": "0",
                "price": "1.00",
            }
        )

        self.assertEqual(response.status_code, 200)
        registration = EventRegistration.objects.get(user=self.user)
        self.assertEqual(registration.unit_price, Decimal("50.00"))
        self.assertEqual(registration.total, Decimal("100.00"))

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_unknown_ticket_is_404(self):
        other = make_ticket(make_event(title="Elsewhere"))
        response = self._post({"ticket_id": other.pk})
        self.assertEqual(response.status_code, 404)

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_unknown_provider_is_rejected_and_seat_released(self):
        response = self._post({"ticket_id": self.ticket.pk, "provider": "bitcoin"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "unknown_provider")
        self.assertFalse(
            EventRegistration.objects.filter(user=self.user, status="pending").exists()
        )

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_sold_out_checkout_returns_waitlist_without_payment(self):
        TicketType.objects.filter(pk=self.ticket.pk).update(capacity=1)
        other = make_user(2)
        register(user=other, event=self.event, ticket=self.ticket)

        response = self._post({"ticket_id": self.ticket.pk, "provider": "stripe"})

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["registration"]["status"], "waitlisted")
        self.assertIsNone(payload["payment"])

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_missing_provider_does_not_hold_a_seat(self):
        response = self._post({"ticket_id": self.ticket.pk})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "provider_required")
        self.assertFalse(
            EventRegistration.objects.filter(
                user=self.user, event=self.event, status__in=["pending", "confirmed"]
            ).exists()
        )

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_double_checkout_is_rejected(self):
        first = self._post({"ticket_id": self.ticket.pk, "provider": "stripe"})
        self.assertEqual(first.status_code, 200)

        second = self._post({"ticket_id": self.ticket.pk, "provider": "stripe"})
        self.assertEqual(second.status_code, 400)
        self.assertEqual(second.json()["code"], "already_registered")


class EventDetailTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.event = make_event(title="Detail Symposium")
        self.ticket = make_ticket(self.event, price=Decimal("25.00"), capacity=30)

    def test_detail_returns_event_tickets_and_free_flag(self):
        response = self.client.get(
            reverse("events_api:event-detail", kwargs={"slug": self.event.slug})
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["title"], "Detail Symposium")
        self.assertFalse(payload["is_free"])
        self.assertEqual(len(payload["tickets"]), 1)
        self.assertEqual(payload["tickets"][0]["price"], "25.00")
        self.assertEqual(payload["tickets"][0]["seats_remaining"], 30)
        self.assertIsNone(payload["my_registration"])
        self.assertFalse(payload["authenticated"])

    def test_detail_shows_my_registration_when_signed_in(self):
        user = make_user(1)
        register(user=user, event=self.event, ticket=self.ticket)
        self.client.force_login(user)

        response = self.client.get(
            reverse("events_api:event-detail", kwargs={"slug": self.event.slug})
        )

        self.assertEqual(response.json()["my_registration"]["status"], "pending")

    def test_detail_404_for_unknown_or_hidden_event(self):
        response = self.client.get(
            reverse("events_api:event-detail", kwargs={"slug": "no-such-event"})
        )
        self.assertEqual(response.status_code, 404)

        # Visibility is derived from status; a draft is the hidden state.
        self.event.status = "draft"
        self.event.save()
        response = self.client.get(
            reverse("events_api:event-detail", kwargs={"slug": self.event.slug})
        )
        self.assertEqual(response.status_code, 404)


class MyRegistrationsTest(TestCase):
    def setUp(self):
        self.alice = make_user(1)
        self.bob = make_user(2)
        self.client = Client()
        self.event = make_event()

    def test_list_only_returns_the_signed_in_users_rows(self):
        register(user=self.alice, event=self.event)
        register(user=self.bob, event=self.event)

        self.client.force_login(self.alice)
        response = self.client.get(registrations_url())

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["upcoming"]), 1)
        self.assertEqual(len(payload["past"]), 0)
        self.assertNotEqual(
            payload["upcoming"][0]["id"],
            EventRegistration.objects.get(user=self.bob).pk,
        )

    def test_cancel_own_registration(self):
        reg = register(user=self.alice, event=self.event)
        self.client.force_login(self.alice)

        response = self.client.post(
            cancel_url(reg.pk),
            data=json.dumps({"reason": "Conflicted."}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["registration"]["status"], "cancelled")

        # Idempotent: a second cancel answers 200 without changing anything.
        again = self.client.post(
            cancel_url(reg.pk),
            data="{}",
            content_type="application/json",
        )
        self.assertEqual(again.status_code, 200)
        self.assertEqual(again.json()["registration"]["status"], "cancelled")

    def test_cannot_cancel_someone_elses_registration(self):
        reg = register(user=self.bob, event=self.event)
        status_before = reg.status
        self.client.force_login(self.alice)

        response = self.client.post(cancel_url(reg.pk))

        self.assertEqual(response.status_code, 404)
        reg.refresh_from_db()
        self.assertEqual(reg.status, status_before)

    def test_profile_panel_lists_only_own_registrations(self):
        """The Django profile view never accepts another user's id.

        The page itself is rendered through templates that ``{% load unfold %}``,
        and the test environment stubs that library out (see ``tests/conftest.py``),
        so the assertion targets the view context instead of the full HTTP body.
        """
        from django.test import RequestFactory

        from apps.pages.profile.views import RegistrationsView

        register(user=self.alice, event=self.event)
        register(user=self.bob, event=self.event)

        request = RequestFactory().get("/profile/registrations/")
        request.user = self.alice
        context = RegistrationsView().get_context_data(request)

        upcoming = context["upcoming_registrations"]
        self.assertEqual([reg.user_id for reg in upcoming], [self.alice.pk])
        self.assertEqual(context["registrations_count"], 1)
        self.assertEqual(EventRegistration.objects.filter(user=self.alice).count(), 1)

    @override_settings(PAYMENTS_MOCK_MODE=True)
    def test_checkout_for_free_event_confirms_immediately(self):
        free = make_event(title="Free Lunch And Learn", is_free=True)
        free_ticket = make_ticket(free, price=Decimal("0.00"), capacity=200)
        self.client.force_login(self.alice)

        response = self.client.post(
            checkout_url(free.slug),
            data=json.dumps({"ticket_id": free_ticket.pk, "quantity": 3}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["registration"]["status"], "confirmed")
        self.assertIsNone(response.json()["payment"])
        self.assertTrue(
            EventRegistration.objects.filter(user=self.alice, event=free, status="confirmed").exists()
        )
