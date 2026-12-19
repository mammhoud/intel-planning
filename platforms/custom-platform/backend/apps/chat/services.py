"""Service functions for creating and accessing chat conversations.

All write paths validate authentication, access and non-blank message bodies at
the service boundary so views and future integrations share the same rules.
"""

from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import ChatAttachment, ChatMessage, Conversation, ConversationParticipant

#: Uploads larger than this are rejected at the service boundary (PL-135).
MAX_ATTACHMENT_BYTES = 20 * 1024 * 1024

#: Attachment kinds accepted from the composer.
ALLOWED_ATTACHMENT_TYPES = (
    "image/png", "image/jpeg", "image/gif", "image/webp", "image/svg+xml",
    "application/pdf", "text/plain", "text/csv",
    "application/zip", "application/vnd.ms-excel",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
)


def can_access(user, conversation: Conversation) -> bool:
    """Participants and staff may read a conversation."""
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_staff", False):
        return True
    return conversation.participants.filter(user=user).exists()


def _ensure_participant(conversation, user, role) -> ConversationParticipant:
    participant, _ = ConversationParticipant.objects.get_or_create(
        conversation=conversation, user=user, defaults={"role": role}
    )
    return participant


@transaction.atomic
def course_conversation(course, user) -> Conversation:
    """Get or create the requesting learner's conversation with a course."""
    conversation, created = Conversation.objects.get_or_create(
        course=course,
        created_by=user,
        defaults={"subject": course.title},
    )
    is_teacher = course.instructor_id == user.id
    _ensure_participant(
        conversation,
        user,
        ConversationParticipant.Role.TEACHER
        if is_teacher
        else ConversationParticipant.Role.STUDENT,
    )
    if course.instructor_id and course.instructor_id != user.id:
        _ensure_participant(
            conversation, course.instructor, ConversationParticipant.Role.TEACHER
        )
    return conversation


@transaction.atomic
def workspace_conversation(workspace, user) -> Conversation:
    """Get or create a conversation for a workspace and its owner/requester."""
    conversation, created = Conversation.objects.get_or_create(
        workspace=workspace,
        created_by=user,
        defaults={"subject": workspace.name},
    )
    _ensure_participant(
        conversation, user, ConversationParticipant.Role.WORKSPACE_OWNER
    )
    if workspace.creator_id and workspace.creator_id != user.id:
        _ensure_participant(
            conversation,
            workspace.creator,
            ConversationParticipant.Role.WORKSPACE_OWNER,
        )
    return conversation


@transaction.atomic
def post_message(conversation: Conversation, user, body: str) -> ChatMessage:
    """Append a non-blank message from an authorized participant."""
    if not can_access(user, conversation):
        raise PermissionError("You do not have access to this conversation.")
    body = (body or "").strip()
    if not body:
        raise ValidationError("Message cannot be empty.")
    message = ChatMessage.objects.create(
        conversation=conversation, sender=user, body=body
    )
    message.read_by.add(user)
    Conversation.objects.filter(pk=conversation.pk).update(
        last_message_at=message.created_at
    )
    from .notifications import queue_message_notifications

    queue_message_notifications(message.pk)
    return message


def add_attachment(conversation: Conversation, user, uploaded_file) -> ChatAttachment:
    """Store an uploaded file for a conversation (drag-drop composer path).

    The attachment is created unbound; ``attach_to_message`` links it to the
    message the composer sends in the same request.
    """
    if not can_access(user, conversation):
        raise PermissionError("You do not have access to this conversation.")
    if uploaded_file is None:
        raise ValidationError("No file was uploaded.")
    content_type = getattr(uploaded_file, "content_type", "") or ""
    if content_type and content_type not in ALLOWED_ATTACHMENT_TYPES:
        raise ValidationError(f"Unsupported file type: {content_type}")
    if uploaded_file.size > MAX_ATTACHMENT_BYTES:
        raise ValidationError(
            f"File is larger than the {MAX_ATTACHMENT_BYTES // (1024 * 1024)} MB limit."
        )
    attachment = ChatAttachment.objects.create(
        conversation=conversation,
        uploaded_by=user,
        file=uploaded_file,
        original_name=getattr(uploaded_file, "name", "")[:255],
        content_type=content_type[:120],
        size=uploaded_file.size,
    )
    return attachment


def attach_to_message(attachment: ChatAttachment, message: ChatMessage) -> ChatAttachment:
    """Link a pending attachment to the message it belongs to."""
    attachment.message = message
    attachment.save(update_fields=["message"])
    return attachment


def attach_to_message_for_request(request, conversation: Conversation, message: ChatMessage) -> list:
    """Bind every ``attachment`` id posted with a message to that message.

    The composer uploads first (``upload_attachment``) and then sends the
    message carrying the returned attachment ids, so one request stores both
    halves consistently.
    """
    raw_ids = request.POST.getlist("attachments")
    ids = [value for value in raw_ids if str(value).isdigit()]
    if not ids:
        return []
    pending = ChatAttachment.objects.filter(
        pk__in=ids, conversation=conversation, message__isnull=True
    )
    linked = []
    for attachment in pending:
        linked.append(attach_to_message(attachment, message))
    return linked


@transaction.atomic
def mark_read(conversation: Conversation, user) -> None:
    """Mark every message in the conversation as read by the user."""
    if not can_access(user, conversation):
        raise PermissionError("You do not have access to this conversation.")
    ConversationParticipant.objects.filter(conversation=conversation, user=user).update(
        last_read_at=timezone.now()
    )
    unread_ids = (
        conversation.messages.exclude(read_by=user).values_list("id", flat=True)
    )
    through = ChatMessage.read_by.through
    through.objects.bulk_create(
        [through(chatmessage_id=message_id, user_id=user.pk) for message_id in unread_ids],
        ignore_conflicts=True,
    )


def thread_messages(conversation: Conversation):
    """Messages of a conversation with sender + attachments prefetched."""
    return list(
        conversation.messages.select_related("sender").prefetch_related(
            "attachment_files", "read_by"
        )
    )


def inbox_conversations(user):
    """Conversations the user participates in, newest activity first."""
    return (
        Conversation.objects.filter(participants__user=user)
        .select_related("course", "workspace", "created_by")
        .prefetch_related("participants__user", "messages")
        .distinct()
    )


def unread_count(user) -> int:
    """Count unread messages sent to the user in their conversations."""
    if user is None or not getattr(user, "is_authenticated", False):
        return 0
    return (
        ChatMessage.objects.filter(conversation__participants__user=user)
        .exclude(sender=user)
        .exclude(read_by=user)
        .distinct()
        .count()
    )


def thread_messages_since(conversation: Conversation, since_id: int | None = None):
    """Messages newer than ``since_id`` (PL-140 cursor fragment).

    When ``since_id`` is None, returns all messages (same as ``thread_messages``).
    This powers the incremental polling fragment so the thread doesn't re-render
    the whole list on every poll.
    """
    qs = conversation.messages.select_related("sender").prefetch_related(
        "attachment_files", "read_by"
    )
    if since_id is not None:
        qs = qs.filter(pk__gt=since_id)
    return list(qs)