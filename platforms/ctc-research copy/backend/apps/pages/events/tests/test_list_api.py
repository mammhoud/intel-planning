"""The /apis/events/ index (search, filters, archive) and organizer surface."""

from __future__ import annotations

import json
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.handlers.models.manage.event import Event
from apps.pages.accounts.models import Person

User = get_user_model()


def make_event(**kwargs):
    defaults = {
        "title": "Index Event",
        "is_active": True,
        "status": "published",
    }
    defaults.update(kwargs)
    return Event.objects.create(**defaults)


def list_url() -> str:
    return reverse("events_api:event-list")


def organizer_url() -> str:
    return reverse("events_api:organizer-events")


def slugs(payload) -> list[str]:
    return [row["slug"] for row in payload["results"]]


class EventIndexFiltersTest(TestCase):
    def setUp(self):
        self.client = Client()
        now = timezone.now()
        self.past = make_event(
            title="Past Diagnostics Forum",
            event_type=Event.EventType.CONFERENCE,
            start_date=now - timedelta(days=30),
            location="Stockholm",
        )
        self.upcoming = make_event(
            title="Upcoming Webinar on Evidence",
            event_type=Event.EventType.WEBINAR,
            start_date=now + timedelta(days=10),
        )
        self.in_person = make_event(
            title="Upcoming Workshop in Lund",
            event_type=Event.EventType.IN_PERSON,
            start_date=now + timedelta(days=20),
            location="Lund",
        )
        self.hidden = make_event(
            title="Hidden Draft",
            start_date=now + timedelta(days=5),
            status="draft",
        )

    def test_default_list_is_upcoming_only(self):
        response = self.client.get(list_url())
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["filters"]["when"], "upcoming")
        self.assertIn(self.upcoming.slug, slugs(payload))
        self.assertIn(self.in_person.slug, slugs(payload))
        self.assertNotIn(self.past.slug, slugs(payload))
        self.assertNotIn(self.hidden.slug, slugs(payload))

    def test_past_archive_returns_only_finished_events(self):
        payload = self.client.get(list_url(), {"when": "past"}).json()
        self.assertEqual(slugs(payload), [self.past.slug])

    def test_search_matches_title_description_and_location(self):
        by_title = self.client.get(list_url(), {"q": "evidence"}).json()
        self.assertEqual(slugs(by_title), [self.upcoming.slug])

        by_location = self.client.get(list_url(), {"q": "lund"}).json()
        self.assertEqual(slugs(by_location), [self.in_person.slug])

    def test_type_filter(self):
        payload = self.client.get(list_url(), {"type": Event.EventType.IN_PERSON}).json()
        self.assertEqual(slugs(payload), [self.in_person.slug])

    def test_unknown_type_is_ignored_not_errored(self):
        payload = self.client.get(list_url(), {"type": "not-a-type"}).json()
        self.assertEqual(payload["filters"]["type"], "")
        self.assertEqual(payload["count"], 2)

    def test_location_mode_filter(self):
        online = self.client.get(list_url(), {"mode": "online"}).json()
        self.assertEqual(slugs(online), [self.upcoming.slug])

        located = self.client.get(list_url(), {"mode": "in_person"}).json()
        self.assertEqual(slugs(located), [self.in_person.slug])

    def test_pagination_reports_pages(self):
        payload = self.client.get(list_url(), {"per_page": 1, "page": 2}).json()
        self.assertEqual(payload["count"], 2)
        self.assertEqual(payload["pages"], 2)
        self.assertEqual(len(payload["results"]), 1)

    def test_per_page_is_capped(self):
        payload = self.client.get(list_url(), {"per_page": 9999}).json()
        self.assertEqual(payload["per_page"], 50)

    def test_rows_carry_the_card_fields_the_frontend_renders(self):
        row = self.client.get(list_url(), {"q": "webinar"}).json()["results"][0]
        for key in (
            "slug",
            "title",
            "short_description",
            "event_type_label",
            "location_mode",
            "is_free",
            "seats_remaining",
        ):
            self.assertIn(key, row)
        self.assertEqual(row["location_mode"], "online")


class OrganizerSurfaceTest(TestCase):
    def setUp(self):
        self.client = Client()

    def _login(self, user):
        self.client.force_login(user)

    def test_anonymous_gets_401(self):
        self.assertEqual(self.client.get(organizer_url()).status_code, 401)
        self.assertEqual(
            self.client.post(organizer_url(), data="{}", content_type="application/json").status_code,
            401,
        )

    def test_regular_account_cannot_organize(self):
        user = User.objects.create_user(username="reader", email="r@example.org", password="x")
        self._login(user)
        payload = self.client.get(organizer_url()).json()
        self.assertFalse(payload["can_organize"])

        response = self.client.post(
            organizer_url(),
            data=json.dumps({"title": "Should not exist"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["code"], "not_organizer")
        self.assertFalse(Event.objects.filter(title="Should not exist").exists())

    def test_staff_can_create_a_draft_event(self):
        staff = User.objects.create_user(
            username="organizer", email="o@example.org", password="x", is_staff=True
        )
        self._login(staff)
        self.assertTrue(self.client.get(organizer_url()).json()["can_organize"])

        response = self.client.post(
            organizer_url(),
            data=json.dumps(
                {
                    "title": "New Evidence Seminar",
                    "event_type": Event.EventType.SEMINAR,
                    "start_date": (timezone.now() + timedelta(days=7)).isoformat(),
                    "location": "Uppsala",
                    "capacity": 40,
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        event = Event.objects.get(title="New Evidence Seminar")
        self.assertEqual(event.organizer, staff)
        self.assertEqual(event.event_type, Event.EventType.SEMINAR)
        # A new event is a draft until the organizer publishes it.
        self.assertFalse(event.is_visible)
        self.assertEqual(response.json()["event"]["slug"], event.slug)

    def test_employee_profile_type_can_organize(self):
        employee = User.objects.create_user(
            username="employee", email="e@example.org", password="x"
        )
        # ``Person`` carries the profile type the organizer gate reads.
        Person.objects.get_or_create(
            user=employee,
            defaults={
                "first_name": "Em",
                "last_name": "Ployee",
                "email": employee.email,
            },
        )
        profile = Person.objects.get(user=employee)
        profile.profile_type = "EMP"
        profile.save(update_fields=["profile_type"])

        self._login(employee)
        self.assertTrue(self.client.get(organizer_url()).json()["can_organize"])

    def test_create_requires_a_title(self):
        staff = User.objects.create_user(
            username="organizer2", email="o2@example.org", password="x", is_staff=True
        )
        self._login(staff)
        response = self.client.post(
            organizer_url(),
            data=json.dumps({"description": "no title"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "title_required")
