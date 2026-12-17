"""NotesService — reconstructed from the notes view call sites.

The original service module is missing (``management/services/`` was an
empty package); the methods below match how ``apps.core.views.notes`` and
``apps.handlers.views.notes`` call ``NotesService``.
"""

from __future__ import annotations

import uuid as uuid_mod

from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

from apps.handlers.models.profiles.note import Note


class NotesService:
    """CRUD + pin/archive helpers around the profile Note model."""

    @staticmethod
    def get_user_notes(user):
        """Notes created by ``user`` (pinned ordering handled by callers)."""
        return Note.objects.filter(created_by=user).order_by("-is_pinned", "-created_at")

    @staticmethod
    def create_note(user, title: str, content: str, content_type=None, object_id=None):
        """Create a note owned by ``user``."""
        if content_type is None:
            content_type = ContentType.objects.get_for_model(user.__class__)
        note = Note(
            title=title,
            content=content,
            content_type=content_type,
            object_id=object_id or uuid_mod.uuid4(),
            created_by=user,
        )
        note.save()
        return note

    @staticmethod
    def update_note(note, title: str, content: str):
        """Update title/content of an existing note."""
        note.title = title
        note.content = content
        note.save(update_fields=["title", "content", "updated_at"])
        return note

    @staticmethod
    def delete_note(note):
        """Delete a note."""
        note.delete()

    @staticmethod
    def pin_note(note):
        """Pin a note."""
        note.is_pinned = True
        note.pinned_at = timezone.now()
        note.save(update_fields=["is_pinned", "pinned_at", "updated_at"])
        return note

    @staticmethod
    def unpin_note(note):
        """Unpin a note."""
        note.is_pinned = False
        note.pinned_at = None
        note.save(update_fields=["is_pinned", "pinned_at", "updated_at"])
        return note

    @staticmethod
    def archive_note(note):
        """Archive a note."""
        note.is_archived = True
        note.archived_at = timezone.now()
        note.save(update_fields=["is_archived", "archived_at", "updated_at"])
        return note

    @staticmethod
    def search_notes(user, query: str):
        """Text search across the user's notes (title/content/summary)."""
        from django.db.models import Q

        qs = NotesService.get_user_notes(user)
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(content__icontains=query)
                | Q(summary__icontains=query)
            )
        return qs
