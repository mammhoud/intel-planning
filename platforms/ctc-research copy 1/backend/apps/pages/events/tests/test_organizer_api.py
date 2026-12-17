"""Organizer ticket CRUD, registration listing, and attendee CSV export."""

from __future__ import annotations

import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.handlers.models.manage.event import Event
from apps.pages.events.models import TicketType
from apps.pages.events.services import register

User = get_user_model()


def make_user(name: str, *, staff: bool = False):
    return User.objects.create_user(
        username=name,
        email=f"{name}@example.org",
        password="x",
        is_staff=staff,
    )


def make_event(organizer, **kwargs):
    defaults = {
        "title": "Organizer Event",
        "organizer": organizer,
        "status": "draft",
        "is_active": True,
    }
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


def json_post(client, url, payload):
    return client.post(url, data=json.dumps(payload), content_type="application/json")


def json_patch(client, url, payload):
    return client.patch(url, data=json.dumps(payload), content_type="application/json")


class OrganizerTicketApiTest(TestCase):
    def setUp(self):
        self.owner = make_user("owner")
        self.other = make_user("other")
        self.staff = make_user("staffer", staff=True)
        self.event = make_event(self.owner)
        self.client = Client()
        self.client.force_login(self.owner)

    def tickets_url(self):
        return reverse("events_api:organizer-tickets", kwargs={"slug": self.event.slug})

    def test_owner_can_create_list_update_and_delete_a_ticket(self):
        created = json_post(
            self.client,
            self.tickets_url(),
            {"name": "Early bird", "price": "25.00", "capacity": 10},
        )
        self.assertEqual(created.status_code, 201)
        ticket_id = created.json()["ticket"]["id"]
        self.assertEqual(created.json()["ticket"]["seats_remaining"], 10)

        listed = self.client.get(self.tickets_url())
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()["tickets"]), 1)
        self.assertTrue(listed.json()["can_edit"])

        detail_url = reverse(
            "events_api:organizer-ticket-detail",
            kwargs={"slug": self.event.slug, "pk": ticket_id},
        )
        patched = json_patch(self.client, detail_url, {"price": "30.00", "capacity": 4})
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(patched.json()["ticket"]["price"], "30.00")
        self.assertEqual(patched.json()["ticket"]["capacity"], 4)

        deleted = self.client.delete(detail_url)
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(TicketType.objects.filter(pk=ticket_id).exists())

    def test_non_owner_cannot_manage_tickets(self):
        self.client.force_login(self.other)

        self.assertEqual(self.client.get(self.tickets_url()).status_code, 403)

        self.client.force_login(self.owner)
        json_post(self.client, self.tickets_url(), {"name": "Standard", "price": "10.00"})
        self.client.force_login(self.other)
        self.assertEqual(
            json_post(self.client, self.tickets_url(), {"name": "Hax", "price": "0"}).status_code,
            403,
        )

    def test_anonymous_is_rejected(self):
        self.client.logout()

        self.assertEqual(self.client.get(self.tickets_url()).status_code, 401)

    def test_published_event_is_locked_for_the_organizer_but_not_staff(self):
        published = make_event(self.owner, title="Published Event", status="published")
        url = reverse("events_api:organizer-tickets", kwargs={"slug": published.slug})

        locked = json_post(self.client, url, {"name": "Late tier", "price": "10.00"})
        self.assertEqual(locked.status_code, 403)
        self.assertEqual(locked.json()["code"], "ticket_locked")

        self.client.force_login(self.staff)
        allowed = json_post(self.client, url, {"name": "Late tier", "price": "10.00"})
        self.assertEqual(allowed.status_code, 201)


class OrganizerRegistrationsApiTest(TestCase):
    def setUp(self):
        self.owner = make_user("regowner")
        self.attendee = make_user("regattendee")
        self.event = make_event(self.owner, title="Exported Event", status="published")
        self.ticket = TicketType.objects.create(
            event=self.event, name="Standard", price=Decimal("0.00"), currency="USD"
        )
        self.registration = register(
            user=self.attendee, event=self.event, ticket=self.ticket
        )
        self.client = Client()
        self.client.force_login(self.owner)

    def test_owner_sees_registrations_with_attendees(self):
        url = reverse(
            "events_api:organizer-registrations", kwargs={"slug": self.event.slug}
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["registrations"]), 1)
        row = payload["registrations"][0]
        self.assertEqual(row["user"]["username"], "regattendee")
        self.assertEqual(row["attendees"][0]["email"], "regattendee@example.org")

    def test_attendee_export_is_csv_with_checked_in_column(self):
        url = reverse(
            "events_api:organizer-registrations-export",
            kwargs={"slug": self.event.slug},
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("text/csv"))
        body = response.content.decode()
        self.assertIn("registration_id,status,ticket", body)
        self.assertIn("regattendee@example.org", body)
        self.assertIn("checked_in_at", body)

    def test_non_owner_cannot_export(self):
        self.client.force_login(make_user("outsider"))
        url = reverse(
            "events_api:organizer-registrations-export",
            kwargs={"slug": self.event.slug},
        )

        self.assertEqual(self.client.get(url).status_code, 403)
