"""Unfold admin for conversations and chat messages."""

from __future__ import annotations

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display

from .models import (
    ChatAttachment,
    ChatMessage,
    Conversation,
    ConversationParticipant,
)


class ConversationParticipantInline(TabularInline):
    model = ConversationParticipant
    extra = 0
    fields = ("user", "role", "last_read_at")
    readonly_fields = ("last_read_at",)
    show_change_link = True


class ChatMessageInline(TabularInline):
    model = ChatMessage
    extra = 0
    fields = ("sender", "body", "created_at")
    readonly_fields = ("sender", "body", "created_at")
    show_change_link = True


@admin.register(Conversation)
class ConversationAdmin(ModelAdmin):
    list_display = [
        "subject",
        "course",
        "workspace",
        "created_by",
        "archived_badge",
        "last_message_at",
    ]
    list_filter = ["is_archived", "course", "workspace"]
    search_fields = ["subject", "course__title", "workspace__name", "created_by__email"]
    autocomplete_fields = ["course", "workspace", "created_by"]
    readonly_fields = ["created_at", "updated_at", "last_message_at"]
    inlines = [ConversationParticipantInline, ChatMessageInline]
    date_hierarchy = "created_at"

    @display(description=_("Archived"), label={True: "warning", False: "success"})
    def archived_badge(self, obj: Conversation) -> bool:
        return obj.is_archived


@admin.register(ChatMessage)
class ChatMessageAdmin(ModelAdmin):
    list_display = ["conversation", "sender", "preview", "created_at"]
    list_filter = ["created_at", "conversation__course"]
    search_fields = ["body", "sender__email", "conversation__subject"]
    autocomplete_fields = ["conversation", "sender"]
    filter_horizontal = ["read_by"]
    readonly_fields = ["created_at"]

    @display(description=_("Message"))
    def preview(self, obj: ChatMessage) -> str:
        return obj.body[:80]


class ChatAttachmentInline(TabularInline):
    model = ChatAttachment
    extra = 0
    fields = ("original_name", "content_type", "size", "file", "uploaded_by")
    readonly_fields = ("uploaded_by",)
    show_change_link = True


@admin.register(ChatAttachment)
class ChatAttachmentAdmin(ModelAdmin):
    list_display = [
        "original_name",
        "conversation",
        "uploaded_by",
        "content_type",
        "size_display",
        "created_at",
    ]
    list_filter = ["content_type", "created_at", "conversation"]
    search_fields = ["original_name", "conversation__subject", "uploaded_by__email"]
    autocomplete_fields = ["conversation", "message", "uploaded_by"]
    readonly_fields = ["created_at"]

    @display(description=_("Size"))
    def size_display(self, obj: ChatAttachment) -> str:
        return obj.human_size