"""Wagtail snippet registration for the handlers app."""

from wagtail.snippets.models import register_snippet

from apps.handlers.models.manage.company import Organization
from apps.handlers.snippets.manage.event_translations import EventTranslationViewSet
from apps.handlers.snippets.manage.events import EventViewSet

register_snippet(Organization)
register_snippet(EventViewSet)
register_snippet(EventTranslationViewSet)
