"""Recoverable, deterministic context selection for planning workflows.
The module operates only on context records explicitly supplied by the caller.
It does not crawl repositories or silently discard omitted content.
"""
from __future__ import annotations
import hashlib
from dataclasses import dataclass, field
from typing import Iterable

@dataclass(frozen=True)
class ContextItem:
    """One verified context record eligible for a bounded prompt."""
    key: str
    content: str
    source: str
    priority: int = 0
    required: bool = False
    category: str = "reference"

@dataclass(frozen=True)
class ContextBundle:
    """Selected context plus handles for recovering omitted source text."""
    content: str
    included_keys: tuple[str, ...]
    omitted_handles: tuple[str, ...]
    total_characters: int
    budget_characters: int
    over_budget: bool
    fingerprint: str
    _recovery: dict[str, str] = field(repr=False, compare=False)

    def retrieve(self, handle: str) -> str:
        """Return the exact original text for an omission handle."""
        try:
            return self._recovery[handle]
        except KeyError as exc:
            raise KeyError(f"unknown context recovery handle: {handle}") from exc

class ContextAssembler:
    """Select high-value context while retaining exact omitted text in memory."""
    def __init__(self, max_characters: int = 12_000) -> None:
        """Create an assembler with a positive character budget."""
        if not isinstance(max_characters, int) or max_characters < 1:
            raise ValueError("max_characters must be a positive integer")
        self.max_characters = max_characters

    @staticmethod
    def _render(item: ContextItem) -> str:
        """Render one record with provenance and category."""
        return f"### {item.key} [{item.category}]\nSource: {item.source}\n\n{item.content}"

    @staticmethod
    def _handle(item: ContextItem) -> str:
        """Create a deterministic, content-addressed recovery handle."""
        payload = f"{item.key}\0{item.source}\0{item.content}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def assemble(self, items: Iterable[ContextItem]) -> ContextBundle:
        """Build a deterministic context bundle from supplied records.

        Required records are always retained, even when they exceed the budget.
        Optional records are selected by descending priority and stable key.
        Omitted records remain recoverable through the returned bundle.
        """
        records = list(items)
        keys = [item.key for item in records]
        if any(not key.strip() for key in keys):
            raise ValueError("context item keys must be non-empty")
        if len(keys) != len(set(keys)):
            raise ValueError("context item keys must be unique")
        if any(not isinstance(item.content, str) for item in records):
            raise ValueError("context item content must be text")
        required = sorted((i for i in records if i.required),
                          key=lambda i: (-i.priority, i.key))
        optional = sorted((i for i in records if not i.required),
                          key=lambda i: (-i.priority, i.key))
        selected = list(required)
        used = len("\n\n".join(self._render(i) for i in selected))
        omitted = []
        for item in optional:
            extra = len(self._render(item)) + (2 if selected else 0)
            if used + extra <= self.max_characters:
                selected.append(item)
                used += extra
            else:
                omitted.append(item)
        rendered = "\n\n".join(self._render(i) for i in selected)
        recovery = {self._handle(i): i.content for i in omitted}
        return ContextBundle(
            content=rendered,
            included_keys=tuple(i.key for i in selected),
            omitted_handles=tuple(recovery),
            total_characters=len(rendered),
            budget_characters=self.max_characters,
            over_budget=len(rendered) > self.max_characters,
            fingerprint=hashlib.sha256(rendered.encode("utf-8")).hexdigest(),
            _recovery=recovery,
        )
