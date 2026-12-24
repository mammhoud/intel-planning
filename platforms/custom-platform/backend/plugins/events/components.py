"""Django-fusion components for events.

These components are registered with django-fusion and can be used via
``{% comp "events.EventListFragment" %}`` in templates or rendered as
HTMX fragments.
"""

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django_fusion import Component, register_component
from django_fusion.components import Fragment

from apps.domain.handlers.models.manage_event import Event


@register_component
class EventListFragment(Fragment):
    """Render a list of upcoming events.

    Options:
    - limit: number of events to show (default: 6)
    - show_past: include past events (default: False)
    - event_type: filter by event type (default: all)
    """

    template_name = "events/fragments/event_list.html"
    fragment_name = "event-list"

    class Options:
        limit = 6
        show_past = False
        event_type = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        limit = self.get_option("limit", 6)
        show_past = self.get_option("show_past", False)
        event_type = self.get_option("event_type", "")

        qs = Event.objects.filter(is_visible=True, is_active=True)
        if not show_past:
            qs = qs.filter(
                models.Q(end_date__gte=timezone.now()) | models.Q(end_date__isnull=True)
            )

        if event_type:
            qs = qs.filter(event_type=event_type)

        qs = qs.order_by("start_date")[:limit]
        context["events"] = qs
        return context


@register_component
class EventCreateFragment(Fragment):
    """Form fragment for creating a new event (organizer only)."""

    template_name = "events/fragments/event_create.html"
    fragment_name = "event-create"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["event_types"] = Event.EventType.choices
        return context
