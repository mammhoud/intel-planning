"""Compile concise, quality-preserving prompts from structured sections."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

PROMPT_PROFILES = {"minimal": 1_200, "standard": 4_000, "comprehensive": 10_000}

@dataclass(frozen=True)
class PromptSection:
    """A named prompt section with an explicit selection priority."""
    name: str
    content: str
    required: bool = False
    priority: int = 0

@dataclass(frozen=True)
class PromptCompilation:
    """Deterministic prompt output and a transparent budget report."""
    text: str
    profile: str
    included_sections: tuple[str, ...]
    omitted_sections: tuple[str, ...]
    characters: int
    budget_characters: int
    passed: bool

class PromptCompiler:
    """Compile bounded prompts without truncating required safeguards."""
    def __init__(self, profile: str = "standard",
                 max_characters: int | None = None) -> None:
        """Initialize with a named profile or explicit character budget."""
        if profile not in PROMPT_PROFILES:
            raise ValueError(f"unknown prompt profile: {profile}")
        budget = PROMPT_PROFILES[profile] if max_characters is None else max_characters
        if not isinstance(budget, int) or budget < 1:
            raise ValueError("max_characters must be a positive integer")
        self.profile = profile
        self.max_characters = budget

    @staticmethod
    def _render(section: PromptSection) -> str:
        """Render a section with a stable Markdown heading."""
        return f"## {section.name.strip()}\n{section.content.strip()}"

    def compile(self, outcome: str, *, context: str = "",
                constraints: Iterable[str] = (), acceptance: Iterable[str] = (),
                verification: Iterable[str] = (),
                extra_sections: Iterable[PromptSection] = ()) -> PromptCompilation:
        """Compile outcome, verified context, constraints, acceptance, and checks.

        Required sections are never silently truncated. If they exceed budget,
        the full required text is returned with passed=False for explicit handling.
        """
        if not outcome.strip():
            raise ValueError("outcome must be non-empty")
        sections = [
            PromptSection("Outcome", outcome, True, 10_000),
            PromptSection("Constraints", "\n".join(f"- {v}" for v in constraints), True, 9_000),
            PromptSection("Acceptance", "\n".join(f"- {v}" for v in acceptance), True, 8_000),
            PromptSection("Verification", "\n".join(f"- {v}" for v in verification), True, 7_000),
        ]
        if context.strip():
            sections.append(PromptSection("Verified context", context, False, 100))
        sections.extend(extra_sections)
        names = [s.name.strip().casefold() for s in sections]
        if any(not n for n in names) or len(names) != len(set(names)):
            raise ValueError("prompt section names must be non-empty and unique")
        required = sorted((s for s in sections if s.required),
                          key=lambda s: (-s.priority, s.name.casefold()))
        optional = sorted((s for s in sections if not s.required),
                          key=lambda s: (-s.priority, s.name.casefold()))
        selected = list(required)
        used = len("\n\n".join(self._render(s) for s in selected))
        omitted = []
        for section in optional:
            extra = len(self._render(section)) + (2 if selected else 0)
            if used + extra <= self.max_characters:
                selected.append(section)
                used += extra
            else:
                omitted.append(section)
        text = "\n\n".join(self._render(s) for s in selected)
        return PromptCompilation(text, self.profile, tuple(s.name for s in selected),
            tuple(s.name for s in omitted), len(text), self.max_characters,
            len(text) <= self.max_characters)
