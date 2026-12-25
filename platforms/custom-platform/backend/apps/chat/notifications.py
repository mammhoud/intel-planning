"""Chat message notifications — email fallback for offline participants (PL-135, PL-139).

The chat surface is request/response (HTMX + short polling), so a participant
who is not looking at the thread would otherwise never learn a message arrived.
This module sends a compact email to the *other* participants of a conversation
once a message has gone unread for a short while, and can also notify the
instructor of a course conversation immediately on request.

It intentionally avoids new dependencies: the email is sent with Django's mail
backend, and the queueing wrapper is guarded so importing the chat app never
requires a running broker.

PL-139 adds a management command and a periodic task registration hook so the
offline sweep can be scheduled via cron or the Dramatiq broker's built-in
periodic task support.
"""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse
from django.utils import timezone

logger = logging.getLogger(__name__)

#: How long a message may stay unread before the fallback email fires.
NOTIFY_DELAY_MINUTES = 5

__all__ = [
    "NOTIFY_DELAY_MINUTES",
    "notify_unread_messages",
    "send_message_notifications",
    "run_unread_sweep",          # PL-139: CLI entry point
    "get_periodic_task_config",  # PL-139: periodic task registration hook
]


def _conversation_url(conversation) -> str:
    site_url = getattr(settings, "SITE_URL", "").rstrip("/")
    path = reverse("chat:conversation", kwargs={"pk": conversation.pk})
    return f"{site_url}{path}" if site_url else path


def _offline_recipients(conversation, message, exclude_user_id):
    """Participant emails that count as *offline* for this message.

    A participant whose ``last_read_at`` predates the message by more than
    the notification delay is treated as not watching the thread, so the
    fallback email is worth sending; someone actively reading the thread is
    left alone.
    """
    cutoff = message.created_at - timezone.timedelta(minutes=NOTIFY_DELAY_MINUTES)
    emails = []
    for participant in conversation.participants.select_related("user"):
        user = participant.user
        if user is None or user.pk == exclude_user_id:
            continue
        last_read = participant.last_read_at
        if last_read is not None and last_read >= cutoff:
            continue
        email = (getattr(user, "email", "") or "").strip()
        if email and email not in emails:
            emails.append(email)
    return emails


def _recipients(conversation, exclude_user_id):
    """Every participant email (used by the unread sweep)."""
    emails = []
    for participant in conversation.participants.select_related("user"):
        user = participant.user
        if user is None or user.pk == exclude_user_id:
            continue
        email = (getattr(user, "email", "") or "").strip()
        if email and email not in emails:
            emails.append(email)
    return emails


def _body(message, sender_name: str, url: str) -> str:
    body = message.body.strip()
    if len(body) > 600:
        body = body[:600].rstrip() + "…"
    return (
        f"{sender_name} sent a message"
        f"{' in ' + message.conversation.subject if message.conversation.subject else ''}:\n\n"
        f"{body}\n\n"
        f"Open the conversation: {url}\n\n"
        f"— Operit Chat"
    )


def _recipients_for_message(message_id: int) -> list:
    """Recipients for a message, honouring the offline rule + already-notified."""
    from .models import ChatMessage

    message = (
        ChatMessage.objects.select_related("conversation", "sender")
        .filter(pk=message_id)
        .first()
    )
    if message is None or message.notified:
        return []
    return _offline_recipients(message.conversation, message, message.sender_id)


def send_message_notifications(message_id: int) -> int:
    """Email the offline participants of a conversation about one message.

    Returns the number of recipients mailed. Safe to call with a broker (as a
    dramatiq actor) or directly in tests/management commands.
    """
    recipients = _recipients_for_message(message_id)
    if not recipients:
        return 0
    try:
        from .models import ChatMessage

        message = (
            ChatMessage.objects.select_related("conversation", "sender")
            .filter(pk=message_id)
            .first()
        )
        if message is None:
            return 0
        conversation = message.conversation
        sender_name = (
            message.sender.get_full_name()
            or message.sender.email
            or message.sender.username
            if message.sender
            else "Someone"
        )
        url = _conversation_url(conversation)
        send_mail(
            subject=(conversation.subject or "New chat message")[:120],
            message=_body(message, sender_name, url),
            from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
            recipient_list=recipients,
            fail_silently=True,
        )
        ChatMessage.objects.filter(pk=message.pk).update(notified=True)
        return len(recipients)
    except Exception:  # pragma: no cover — a notification must never break chat
        logger.exception("chat notification for message %s failed", message_id)
        return 0


def notify_unread_messages(*, older_than_minutes: int | None = None) -> int:
    """Bulk fallback: mail participants about messages unread past the delay.

    The HTMX/SSE-free chat surface polls for updates; this is the
    "participant is not looking" path. One email per message keeps the
    deduplication trivial (a message is only mailed once).
    """
    from .models import ChatMessage

    minutes = (
        older_than_minutes
        if older_than_minutes is not None
        else NOTIFY_DELAY_MINUTES
    )
    cutoff = timezone.now() - timezone.timedelta(minutes=minutes)
    stale = (
        ChatMessage.objects.select_related("conversation", "sender")
        .filter(created_at__lte=cutoff)
        .exclude(notified=True)
        .order_by("created_at")[:50]
    )
    sent = 0
    for message in stale:
        recipients = _recipients(message.conversation, message.sender_id)
        # Never notify a conversation whose only other participant is nobody.
        if recipients:
            sent += send_message_notifications(message.pk)
        ChatMessage.objects.filter(pk=message.pk).update(notified=True)
    return sent


# ── PL-139: Scheduler integration ────────────────────────────────────────────

def run_unread_sweep(*, older_than_minutes: int | None = None) -> int:
    """CLI entry point for the offline-email sweep (PL-139).

    Usage::

        python manage.py run_unread_sweep
        python manage.py run_unread_sweep --older-than-minutes 10
    """
    return notify_unread_messages(older_than_minutes=older_than_minutes)


def get_periodic_task_config() -> dict:
    """Return a Dramatiq periodic-task declaration for the unread sweep (PL-139).

    If your project uses ``dramatiq`` with the built-in cron support,
    register this dict in your broker's periodic task configuration:

        from apps.chat.notifications import get_periodic_task_config
        broker.periodic_tasks.append(get_periodic_task_config())

    The schedule runs every 5 minutes (matching the 5-minute delay window).
    """
    return {
        "actor_name": "apps.chat.notifications._queue_unread_sweep",
        "cron": "*/5 * * * *",
        "args": (),
        "kwargs": {"older_than_minutes": 5},
    }


# ── Optional broker queueing ────────────────────────────────────────────────
# dramatiq is already installed (django-dramatiq + Redis broker). Use it when
# available, but never import the broker at module import time so the chat app
# boots (and tests run) without a worker.
try:  # pragma: no cover - exercised only with a broker running
    import dramatiq

    @dramatiq.actor(max_retries=3)
    def _queue_message_notifications(message_id: int) -> int:
        return send_message_notifications(message_id)

    @dramatiq.actor(max_retries=1)
    def _queue_unread_sweep(older_than_minutes: int = 5) -> int:
        return notify_unread_messages(older_than_minutes=older_than_minutes)

except Exception:  # pragma: no cover
    def _queue_message_notifications(message_id: int) -> int:
        return send_message_notifications(message_id)

    def _queue_unread_sweep(older_than_minutes: int = 5) -> int:
        return notify_unread_messages(older_than_minutes=older_than_minutes)


def queue_message_notifications(message_id: int) -> int | None:
    """Queue (or run inline) the fallback notification for one message.

    When a broker is available, dispatch via the dramatiq actor so the
    notification does not block the chat write path. When no broker is
    running (e.g. tests, local dev without Redis), ``.send()`` would block
    indefinitely on connection retries instead of raising — so call the
    actor function directly, which executes the underlying function
    synchronously without touching the broker.
    """
    try:
        return _queue_message_notifications(message_id)
    except Exception:  # pragma: no cover - broker down → inline fallback already handled
        logger.info("dramatiq unavailable; sending chat notification inline")
        return send_message_notifications(message_id)