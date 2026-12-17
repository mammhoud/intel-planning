"""NotificationService — reconstructed shell for the messages service calls.

``apps.handlers.services.messages`` calls ``NotificationService.create_notification``
when the recipient exposes a ``notifications`` manager. The original
notification model/service is missing from this checkout (no migrations
survive), so this shell records the intent and returns ``None`` instead of
failing.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class NotificationService:
    """Creates user notifications (original implementation missing)."""

    @staticmethod
    def create_notification(recipient, title: str = "", message: str = "",
                            notification_type: str = "system", target_object=None):
        """Persist a notification for ``recipient`` when the model exists."""
        manager = getattr(recipient, "notifications", None)
        if manager is None:
            logger.debug(
                "notifications unavailable for recipient %s — model missing from checkout",
                getattr(recipient, "pk", None),
            )
            return None
        try:
            return manager.create(
                title=title,
                message=message,
                notification_type=notification_type,
            )
        except Exception as exc:  # pragma: no cover — defensive
            logger.warning("create_notification failed: %s", exc)
            return None
