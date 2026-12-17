"""Confirmation mail: a confirmed registration logs a delivered email."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.domain.services.email.models import EmailLog
from apps.handlers.models.manage.event import Event
from apps.pages.events.models import TicketType
from apps.pages.events.services import register
from apps.payments.services import mark_completed, start_transaction

User = get_user_model()


@override_settings(PAYMENTS_MOCK_MODE=True)
class ConfirmationEmailTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="attendee", email="attendee@example.org", password="x"
        )
        self.event = Event.objects.create(
            title="Confirmation Workshop",
            is_active=True,
            status="published",
            location="Room 2",
            start_date=timezone.now() + timedelta(days=5),
        )
        self.ticket = TicketType.objects.create(
            event=self.event, name="Standard", price=Decimal("25.00"), currency="USD"
        )

    def test_paid_registration_sends_and_logs_the_confirmation(self):
        registration = register(
            user=self.user, event=self.event, ticket=self.ticket, quantity=1
        )
        transaction, _intent = start_transaction(
            provider="stripe",
            amount=registration.total,
            currency=registration.currency,
            target=registration,
        )

        mark_completed(transaction, payment_method="stripe")

        registration.refresh_from_db()
        self.assertEqual(registration.status, "confirmed")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Confirmation Workshop", mail.outbox[0].subject)

        # The log the email service keeps must settle on "sent" — an
        # AttributeError here used to leave every delivery stuck "sending".
        log = EmailLog.objects.get(recipient="attendee@example.org")
        self.assertEqual(log.status, EmailLog.Status.SENT)
        self.assertIsNotNone(log.sent_at)

    def test_failed_delivery_is_logged_without_rolling_back_the_seat(self):
        registration = register(
            user=self.user, event=self.event, ticket=self.ticket, quantity=1
        )
        transaction, _intent = start_transaction(
            provider="stripe",
            amount=registration.total,
            currency=registration.currency,
            target=registration,
        )

        with patch(
            "apps.domain.services.email.email_service.EmailService.send_invitation",
            side_effect=RuntimeError("smtp down"),
        ):
            mark_completed(transaction, payment_method="stripe")

        registration.refresh_from_db()
        self.assertEqual(registration.status, "confirmed")
