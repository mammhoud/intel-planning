"""Snippet viewset base — re-export of the shared base (accounts app copy).

``apps.pages.accounts`` owned the canonical ``BaseSnippetViewSet``; its source
is missing from this checkout. ``apps.core.snippets.base`` holds the same
shared base utilities, so the accounts namespace re-exports it to keep the
learning/core snippet viewsets importable.
"""

from apps.core.snippets.base import BaseSnippetViewSet, export_to_csv  # noqa: F401
