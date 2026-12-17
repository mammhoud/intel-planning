from django.utils.translation import gettext_lazy as _
from wagtail.snippets.views.snippets import SnippetViewSet

from apps.handlers.models.manage.event import Event, EventTranslation

from ..base import BaseSnippetViewSet


class EventViewSet(BaseSnippetViewSet):
    """Admin interface for managing Events."""

    model = Event
    menu_label = _("Events")
    icon = "date"
    menu_order = 180
    search_fields = ["title", "description", "location"]
    list_filter = ["status", "event_type"]
    ordering = ["-start_date"]

    # ── TABLE CONFIGURATION ─────────────────────────────────────────────
    list_display = [
        "title",
        "status_display",
        "event_type_display",
        "start_date",
        "end_date",
        "organizer",
    ]
    list_export = [
        "title",
        "status",
        "event_type",
        "start_date",
        "end_date",
        "location",
        "organizer",
        "capacity",
        "tags",
    ]
    csv_filename = "events.csv"

    # ── EDIT FORM PANELS ────────────────────────────────────────────────
    panels = [
        "title",
        "slug",
        "description",
        "content",
        "event_type",
        "start_date",
        "end_date",
        "timezone",
        "location",
        "is_online",
        "online_join_url",
        "is_free",
        "capacity",
        "min_quantity",
        "tags",
        "organizer",
        "status",
        "review_note",
    ]

    # ── DISPLAY HELPERS ─────────────────────────────────────────────────
    @staticmethod
    def event_type_display(obj):
        """Display human-readable event type with icon."""
        icons = {
            "workshop": "🛠️",
            "seminar": "🎤",
            "conference": "🏛️",
            "webinar": "💻",
            "meetup": "🤝",
            "other": "📌",
        }
        return f"{icons.get(obj.event_type, '📌')} {obj.get_event_type_display()}"
    event_type_display.short_description = _("Type")

    @staticmethod
    def status_display(obj):
        """Display status with color badge."""
        colors = {
            "draft": "🟡 Draft",
            "pending_review": "🟠 Pending",
            "published": "🟢 Published",
            "cancelled": "🔴 Cancelled",
        }
        return colors.get(obj.status, obj.status)
    status_display.short_description = _("Status")


class EventTranslationViewSet(SnippetViewSet):
    """Admin viewset for EventTranslation snippets."""

    model = EventTranslation
    menu_label = _("Event translations")
    icon = "translate"
    menu_order = 181
    search_fields = ["title", "description", "location"]
    list_filter = ["language"]
    ordering = ["event_id", "language"]

    list_display = ["event", "language", "title", "location"]
    panels = ["event", "language", "title", "description", "location"]


__all__ = ["EventViewSet", "EventTranslationViewSet"]
