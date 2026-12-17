"""Wagtail admin for event registrations and tickets.

Registrations get a staff list with CSV export (attendee sheet for the door);
tickets get price/capacity management. Both live under one Events menu group
beside the Event snippet admin from apps.handlers.
"""

from django.utils.translation import gettext_lazy as _
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSetGroup

from apps.handlers.snippets.base import BaseSnippetViewSet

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

    list_export = ["name", "event", "price", "currency", "capacity", "is_active"]
    csv_filename = "tickets.csv"

    panels = [
        "event",
        "name",
        "description",
        "price",
        "currency",
        "capacity",
        "sales_start",
        "sales_end",
        "is_active",
        "sort_order",
    ]

    @staticmethod
    def capacity_display(obj):
        remaining = obj.seats_remaining
        if remaining is None:
            return f"{obj.seats_taken} sold (unlimited)"
        return f"{remaining} left / {obj.capacity}"
    capacity_display.short_description = _("Seats")


class RegistrationAttendeeViewSet(BaseSnippetViewSet):
    """Read-only attendee sheet with check-in for the event desk."""

    model = RegistrationAttendee
    name = "registrationattendee"
    menu_label = _("Attendees")
    icon = "user"
    menu_order = 177

    list_display = ["first_name", "last_name", "email", "registration", "checked_in_at"]
    list_filter = ["registration__event", "registration__status"]
    search_fields = ["first_name", "last_name", "email", "role"]
    ordering = ["registration__event", "created_at"]

    list_export = [
        "registration__event",
        "registration__user",
        "first_name",
        "last_name",
        "email",
        "role",
        "dietary_needs",
        "access_needs",
        "created_at",
    ]
    csv_filename = "attendees.csv"

    panels = [
        "registration",
        "first_name",
        "last_name",
        "email",
        "role",
        "dietary_needs",
        "access_needs",
    ]


class RegistrationViewSet(BaseSnippetViewSet):
    model = EventRegistration
    name = "eventregistration"
    menu_label = _("Registrations")
    icon = "user"
    menu_order = 176

    list_display = [
        "user",
        "event",
        "status",
        "quantity",
        "total",
        "currency",
        "created_at",
    ]
    list_filter = ["status", "event"]
    search_fields = [
        "user__username",
        "user__email",
        "contact_email",
        "event__title",
    ]
    ordering = ["-created_at"]

    # Attendee sheet export — what the event desk prints.
    list_export = [
        "event",
        "user",
        "contact_email",
        "status",
        "quantity",
        "total",
        "currency",
        "created_at",
        "confirmed_at",
    ]
    csv_filename = "registrations.csv"

    panels = [
        "event",
        "user",
        "ticket",
        "status",
        "quantity",
        "unit_price",
        "total",
        "currency",
        "contact_email",
        "failure_reason",
    ]


class EventsRegistrationsGroup(SnippetViewSetGroup):
    menu_label = _("Events")
    menu_icon = "wagtailfontawesomesvg/solid/ticket.svg"
    menu_order = 175
    items = (TicketTypeViewSet, RegistrationViewSet, RegistrationAttendeeViewSet)


register_snippet(EventsRegistrationsGroup)

__all__ = [
    "EventsRegistrationsGroup",
    "RegistrationViewSet",
    "TicketTypeViewSet",
    "RegistrationAttendeeViewSet",
]
