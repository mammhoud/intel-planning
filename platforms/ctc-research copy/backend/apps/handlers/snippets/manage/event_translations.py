"""Event translation snippet viewset — reconstructed registration shell.

The original viewset's list/panel configuration is missing from this checkout;
this module preserves the registration surface used by
``apps.handlers.wagtail_hooks`` (model reconstructed from migrations/0003).
"""

from wagtail.snippets.views.snippets import SnippetViewSet

from apps.handlers.models.manage.event import EventTranslation


class EventTranslationViewSet(SnippetViewSet):
    """Admin viewset for EventTranslation snippets."""

    model = EventTranslation
