# apps.chat

## Purpose
Course and workspace messaging (teacher/student/workspace owner conversations).

## Owns
- `models.py` — `Conversation`, `ConversationParticipant`, `ChatMessage`, `ChatAttachment`.
- `services.py` — access rules, conversation creation, post/read operations, attachments.
- `views.py`, `urls.py`, `templates/chat/` — inbox/thread/HTMX endpoints.
- `admin.py` — Unfold admin registrations.
- `notifications.py` — offline email fallback + optional dramatiq actor.
- `tests.py` — chat behavior and access tests.

## Depends on
- `apps.domain.models.Workspace` (workspace conversations)
- `plugins.learning.models.Course` and enrollment services (course conversations)

## URLs / namespace
- Mounted: `/chat/`
- Namespace: `chat`
- Key routes: `inbox`, `inbox_unread`, `conversation`, `conversation_messages`, `send_message`, `mark_read`, `upload_attachment`, `start_course`, `start_workspace`

## Installation
1. Add `"apps.chat"` to `INSTALLED_APPS`.
2. Mount URLs before Wagtail catch-all:
   ```python
   path("chat/", include("apps.chat.urls"))
   ```
3. Run migrations:
   ```bash
   python3 manage.py migrate chat
   ```

## PL-135 surfaces (second pass)

- **Attachments** — `ChatAttachment` (migration `0002`) + upload endpoint
  `POST /chat/<pk>/upload/` + composer JS (`assets/static/js/chat-composer.js`)
  posting the returned ids as `attachments[]` with the message.
- **Email fallback** — `notifications.py`: `send_message_notifications` mails
  participants whose `last_read_at` is older than 5 minutes,
  `notify_unread_messages` sweeps the rest, `notified` deduplicates, and an
  optional dramatiq actor degrades to an inline send when no broker runs.
- **Live updates** — HTMX polling (`chat:conversation_messages` every 12s,
  `chat:inbox_unread` every 20s); `mark_read` → 204 + `HX-Trigger: chat:read`.
  No Channels/WebSockets dependency was added.

## PL-138 test surface
- `apps/chat/tests.py` covers conversation access, the 403 path, HTMX/JSON
  sends, enrollment-gated start, attachment uploads (participants only, size
  cap), notification semantics and both polled fragments.
