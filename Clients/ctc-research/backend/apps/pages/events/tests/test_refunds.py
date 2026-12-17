"""Participant refunds: policy window, provider call, idempotency, ownership."""

from __future__ import annotations

import json
from datetime import timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import EventRegistration, TicketType
from apps.pages.events.services import register
from apps.payments.models import PaymentRefund, PaymentTransaction
from apps.payments.services import find_transaction, mark_completed, start_transaction

User = get_user_model()

MOCK_PAYMENTS = dict(PAYMENTS_MOCK_MODE=True)


def make_user(n: int):
    return User.objects.create_user(
        username=f"refundee{n}", email=f"r{n}@example.org", password="x"
    )


def make_event(**kwargs):
    defaults = {
        "title": "Refund Symposium",
        "is_active": True,
        "status": "published",
        "location": "Hall D",
        "start_date": timezone.now() + timedelta(days=10),
    }
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


def make_ticket(event, **kwargs):
    defaults = {"name": "Standard", "price": Decimal("50.00"), "currency": "USD"}
    defaults.update(kwargs)
    return TicketType.objects.create(event=event, **defaults)


def pay_for(registration, provider: str = "stripe"):
    transaction, _intent = start_transaction(
        provider=provider,
        amount=registration.total,
        currency=registration.currency,
        target=registration,
    )
    mark_completed(transaction, payment_method=provider)
    registration.refresh_from_db()
    return transaction


class RefundApiTest(TestCase):
    def setUp(self):
        self.user = make_user(1)
        self.event = make_event()
        self.ticket = make_ticket(self.event)
        self.client = Client()
        self.registration = register(
            user=self.user, event=self.event, ticket=self.ticket, quantity=1
        )

    def refund_url(self, pk: int) -> str:
        return reverse("events_api:registration-refund", kwargs={"pk": pk})

    def _post(self, pk: int, body=None):
        return self.client.post(
            self.refund_url(pk),
            data=json.dumps(body or {}),
            content_type="application/json",
        )

    def test_anonymous_refund_is_rejected(self):
        response = self._post(self.registration.pk)
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "auth_required")

    def test_cannot_refund_someone_elses_registration(self):
        other = make_user(2)
        theirs = register(user=other, event=self.event, ticket=self.ticket)
        self.client.force_login(self.user)

        response = self._post(theirs.pk)

        self.assertEqual(response.status_code, 404)
        theirs.refresh_from_db()
        self.assertEqual(theirs.status, "pending")

    @override_settings(**MOCK_PAYMENTS)
    def test_free_registration_is_cancelled_without_a_refund(self):
        free_event = make_event(title="Free Refund Day", start_date=None)
        free = register(user=self.user, event=free_event)
        self.client.force_login(self.user)

        response = self._post(free.pk)

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["registration"]["status"], "cancelled")
        self.assertIsNone(payload["refund"])
        self.assertEqual(PaymentRefund.objects.count(), 0)

    @override_settings(**MOCK_PAYMENTS)
    @patch("apps.pages.events.services.refunds.get_gateway")
    def test_paid_registration_is_refunded_through_the_provider(self, get_gateway):
        get_gateway.return_value = Mock(refund_payment=Mock(return_value={"id": "re_test_1"}))
        transaction = pay_for(self.registration)
        self.assertEqual(self.registration.status, "confirmed")

        self.client.force_login(self.user)
        response = self._post(self.registration.pk, {"reason": "Schedule clash."})

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["registration"]["status"], "refunded")
        self.assertEqual(payload["refund"]["refund_id"], "re_test_1")
        self.assertEqual(payload["refund"]["amount"], "50.00")

        get_gateway.assert_called_once_with("stripe")
        refund = PaymentRefund.objects.get(refund_id="re_test_1")
        self.assertEqual(refund.amount, Decimal("50.00"))
        transaction.refresh_from_db()
        self.assertEqual(transaction.status, "refunded")

    @override_settings(**MOCK_PAYMENTS)
    @patch("apps.pages.events.services.refunds.get_gateway")
    def test_repeated_refund_returns_the_same_result_without_paying_twice(
        self, get_gateway
    ):
        get_gateway.return_value = Mock(refund_payment=Mock(return_value={"id": "re_test_2"}))
        pay_for(self.registration)
        self.client.force_login(self.user)

        first = self._post(self.registration.pk)
        second = self._post(self.registration.pk)

        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json()["refund"]["refund_id"], "re_test_2")
        self.assertEqual(PaymentRefund.objects.count(), 1)
        # The provider is asked exactly once.
        get_gateway.return_value.refund_payment.assert_called_once()

    @override_settings(**MOCK_PAYMENTS)
    @patch("apps.pages.events.services.refunds.get_gateway")
    def test_refund_window_closes_when_the_event_starts(self, get_gateway):
        pay_for(self.registration)
        Event.objects.filter(pk=self.event.pk).update(
            start_date=timezone.now() - timedelta(hours=1)
        )
        self.client.force_login(self.user)

        response = self._post(self.registration.pk)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["code"], "refund_window_closed")
        get_gateway.return_value.refund_payment.assert_not_called()
        self.registration.refresh_from_db()
        self.assertEqual(self.registration.status, "confirmed")

    @override_settings(**MOCK_PAYMENTS)
    @patch("apps.pages.events.services.refunds.get_gateway")
    def test_provider_failure_keeps_the_registration_confirmed(self, get_gateway):
        from apps.payments.gateways import PaymentGatewayError

        get_gateway.return_value = Mock(
            refund_payment=Mock(side_effect=PaymentGatewayError("provider down"))
        )
        transaction = pay_for(self.registration)
        self.client.force_login(self.user)

        response = self._post(self.registration.pk)

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json()["code"], "refund_failed")
        self.registration.refresh_from_db()
        self.assertEqual(self.registration.status, "confirmed")
        transaction.refresh_from_db()
        self.assertEqual(transaction.status, "completed")

    @override_settings(**MOCK_PAYMENTS)
    def test_paypal_refund_uses_the_capture_id(self):
        transaction = pay_for(self.registration, provider="paypal")
        transaction.metadata = {**transaction.metadata, "capture_id": "CAP_123"}
        transaction.save(update_fields=["metadata"])

        with patch("apps.pages.events.services.refunds.get_gateway") as get_gateway:
            get_gateway.return_value = Mock(
                refund_payment=Mock(return_value={"id": "PAYPAL_REFUND_1"})
            )
            self.client.force_login(self.user)
            response = self._post(self.registration.pk)

        self.assertEqual(response.status_code, 200)
        get_gateway.return_value.refund_payment.assert_called_once_with(
            "CAP_123", amount=Decimal("50.00"), currency="USD"
        )
        self.assertTrue(
            find_transaction(provider="paypal", provider_id=transaction.transaction_id)
            is not None
        )


class OrganizerRefundApiTest(TestCase):
    """The dashboard refunds any registration on an event the caller owns."""

    def setUp(self):
        self.organizer = make_user(10)
        self.attendee = make_user(11)
        self.event = make_event(organizer=self.organizer)
        self.ticket = make_ticket(self.event)
        self.client = Client()
        self.registration = register(
            user=self.attendee, event=self.event, ticket=self.ticket, quantity=1
        )

    def refund_url(self, pk: int) -> str:
        return reverse(
            "events_api:organizer-registration-refund",
            kwargs={"slug": self.event.slug, "pk": pk},
        )

    def test_anonymous_organizer_refund_is_rejected(self):
        response = self.client.post(
            self.refund_url(self.registration.pk),
            data=json.dumps({}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], "auth_required")

    @override_settings(**MOCK_PAYMENTS)
    @patch("apps.pages.events.services.refunds.get_gateway")
    def test_owner_refunds_a_paid_registration(self, get_gateway):
        get_gateway.return_value = Mock(
            refund_payment=Mock(return_value={"id": "re_org_1"})
        )
        pay_for(self.registration)
        self.client.force_login(self.organizer)

        response = self.client.post(
            self.refund_url(self.registration.pk),
            data=json.dumps({"reason": "Attendee request."}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["registration"]["status"], "refunded")
        self.assertIsNotNone(payload["refund"])
        self.registration.refresh_from_db()
        self.assertEqual(self.registration.status, "refunded")

    def test_other_organizer_cannot_refund(self):
        intruder = make_user(12)
        self.client.force_login(intruder)

        response = self.client.post(
            self.refund_url(self.registration.pk),
            data=json.dumps({}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)
        self.registration.refresh_from_db()
        self.assertNotEqual(self.registration.status, "refunded")

    @override_settings(**MOCK_PAYMENTS)
    def test_free_registration_is_cancelled(self):
        free_event = make_event(title="Free Organizer Day", start_date=None, organizer=self.organizer)
        free = register(user=self.attendee, event=free_event)
        self.client.force_login(self.organizer)

        response = self.client.post(
            reverse(
                "events_api:organizer-registration-refund",
                kwargs={"slug": free_event.slug, "pk": free.pk},
            ),
            data=json.dumps({}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        free.refresh_from_db()
        self.assertEqual(free.status, "cancelled")
        self.assertEqual(PaymentRefund.objects.count(), 0)
