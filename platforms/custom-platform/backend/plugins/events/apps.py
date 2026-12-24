"""App configuration for the events plugin."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class EventsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "plugins.events"
    label = "events_registration"
    verbose_name = _("Events")

    def ready(self):  # pragma: no cover - signal wiring
        from . import signals  # noqa: F401
