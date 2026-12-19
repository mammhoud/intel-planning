"""Conversation and message models for teacher/student and workspace chat."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Conversation(models.Model):
    """A thread scoped to a course and/or a workspace."""

    workspace = models.ForeignKey(
        "shared.Workspace",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conversations",
        verbose_name=_("Workspace"),
    )
    course = models.ForeignKey(
        "learning.Course",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conversations",
        verbose_name=_("Course"),
    )
    subject = models.CharField(max_length=255, blank=True, verbose_name=_("Subject"))
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_conversations",
        verbose_name=_("Created by"),
    )
    is_archived = models.BooleanField(default=False, verbose_name=_("Archived"))
    last_message_at = models.DateTimeField(
        null=True, blank=True, verbose_name=_("Last message at")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-last_message_at", "-created_at"]
        verbose_name = _("Conversation")
        verbose_name_plural = _("Conversations")
        indexes = [
            models.Index(fields=["course"]),
            models.Index(fields=["workspace"]),
            models.Index(fields=["-last_message_at"]),
        ]

    def __str__(self) -> str:
        if self.subject:
            return self.subject
        if self.course_id:
            return f"Conversation about {self.course}"
        if self.workspace_id:
            return f"Conversation in {self.workspace}"
        return f"Conversation #{self.pk}"


class ConversationParticipant(models.Model):
    """A user's role and read state inside a conversation."""

    class Role(models.TextChoices):
        STUDENT = "student", _("Student")
        TEACHER = "teacher", _("Teacher")
        WORKSPACE_OWNER = "workspace_owner", _("Workspace owner")

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="participants",
        verbose_name=_("Conversation"),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversation_participations",
        verbose_name=_("User"),
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
        verbose_name=_("Role"),
    )
    last_read_at = models.DateTimeField(
        null=True, blank=True, verbose_name=_("Last read at")
    )
    joined_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Joined at"))

    class Meta:
        verbose_name = _("Conversation participant")
        verbose_name_plural = _("Conversation participants")
        unique_together = [["conversation", "user"]]
        ordering = ["joined_at"]

    def __str__(self) -> str:
        return f"{self.user} ({self.get_role_display()})"


class ChatMessage(models.Model):
    """One message in a conversation."""

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name=_("Conversation"),
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_messages",
        verbose_name=_("Sender"),
    )
    body = models.TextField(verbose_name=_("Message"))
    read_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="read_chat_messages",
        verbose_name=_("Read by"),
    )
    notified = models.BooleanField(
        default=False,
        verbose_name=_("Participants notified"),
        help_text=_("Set once the unread fallback notification was sent."),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Sent at"))

    class Meta:
        verbose_name = _("Chat message")
        verbose_name_plural = _("Chat messages")
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["conversation", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.sender}: {self.body[:40]}"

    @property
    def attachments(self):
        """Files attached to this message (PL-135)."""
        return self.attachment_files.all()


class ChatAttachment(models.Model):
    """A file or image shared inside a conversation (PL-135)."""

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="attachments",
        verbose_name=_("Conversation"),
    )
    message = models.ForeignKey(
        ChatMessage,
        on_delete=models.CASCADE,
        related_name="attachment_files",
        verbose_name=_("Message"),
        null=True,
        blank=True,
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="chat_attachments",
        verbose_name=_("Uploaded by"),
    )
    file = models.FileField(
        upload_to="chat/attachments/%Y/%m/%d/",
        verbose_name=_("File"),
    )
    original_name = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Original name"),
        help_text=_("Name of the file as the participant uploaded it."),
    )
    content_type = models.CharField(max_length=120, blank=True, verbose_name=_("Type"))
    size = models.PositiveIntegerField(default=0, verbose_name=_("Size (bytes)"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Sent at"))

    class Meta:
        verbose_name = _("Chat attachment")
        verbose_name_plural = _("Chat attachments")
        ordering = ["created_at"]
        indexes = [models.Index(fields=["conversation", "created_at"])]

    def __str__(self) -> str:
        return self.original_name or self.file.name

    @property
    def is_image(self) -> bool:
        return self.content_type.startswith("image/")

    @property
    def human_size(self) -> str:
        size = float(self.size or 0)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024 or unit == "GB":
                return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} GB"