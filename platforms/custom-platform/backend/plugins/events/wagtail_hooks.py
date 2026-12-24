"""Wagtail admin for event registrations and tickets.

Registrations get a staff list with CSV export (attendee sheet for the door);
tickets get price/capacity management. Both live under one Events menu group
beside the Event snippet admin from apps.handlers.
"""

from django.utils.translation import gettext_lazy as _
from wagtail import hooks
from wagtail.snippets.views.snippets import SnippetViewSetGroup

from apps.domain.contrib.snippets.base import BaseSnippetViewSet

from .models import EventRegistration, RegistrationAttendee, TicketType


class TicketTypeViewSet(BaseSnippetViewSet):
    model = TicketType
    name = "tickettype"
    menu_label = _("Tickets")
    icon = "tag"
    menu_order = 175

    list_display = ["name", "event", "price", "currency", "capacity_display", "is_active"]
    list_filter = ["is_active", "event"]
    search_fields = ["name", "description", "event__title"]
    ordering = ["event", "sort_order"]

    list_export = ["name", "event", "price", "currency", "capacity", "is_active", "seats_taken", "seats_remaining"]

    inspect_view_enabled = True
    inspect_view_fields = [
        "name",
        "description",
        "event",
        "price",
        "currency",
        "capacity",
        "sales_start",
        "sales_end",
        "is_active",
        "sort_order",
        "seats_taken",
        "seats_remaining",
    ]


class RegistrationAttendeeViewSet(BaseSnippetViewSet):
    model = RegistrationAttendee
    name = "registrationattendee"
    menu_label = _("Attendees")
    icon = "user"
    menu_order = 180

    list_display = ["registration", "first_name", "last_name", "email", "checked_in_at"]
    list_filter = ["checked_in_at", "registration__event"]
    search_fields = ["first_name", "last_name", "email", "registration__user__email"]
    ordering = ["-registration__created_at"]
    inspect_view_enabled = True


class EventRegistrationViewSet(BaseSnippetViewSet):
    model = EventRegistration
    name = "eventregistration"
    menu_label = _("Registrations")
    icon = "doc-full-inverse"
    menu_order = 170

    list_display = ["event", "user", "ticket", "quantity", "total_display", "status", "created_at"]
    list_filter = ["status", "event", "ticket"]
    search_fields = [
        "event__title",
        "user__email",
        "user__username",
        "contact_email",
    ]
    ordering = ["-created_at"]
    inspect_view_enabled = True

    list_export = [
        "event",
        "user",
        "ticket",
        "quantity",
        "unit_price",
        "total",
        "currency",
        "status",
        "created_at",
        "contact_email",
    ]

    def total_display(self, obj):
        return f"{obj.total} {obj.currency}"

    total_display.short_description = _("Total")


class EventsSnippetViewSetGroup(SnippetViewSetGroup):
    menu_label = _("Events")
    menu_icon = "date"
    menu_order = 160
    items = (TicketTypeViewSet, EventRegistrationViewSet, RegistrationAttendeeViewSet)


@hooks.register("register_snippets")
def register_events_snippets():
    from wagtail.snippets.models import register_snippet
    register_snippet(EventsSnippetViewSetGroup)
