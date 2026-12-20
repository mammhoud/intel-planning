"""Deterministic post-generation tuning for Intel Planning artifacts."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class TuningProfile:
    """Describe cleanup and review strictness for one tuning run."""
    name: str
    normalize_whitespace: bool
    deduplicate_bullets: bool
    fail_on_placeholders: bool
    fail_on_missing_headings: bool


TUNING_PROFILES = {
    "minimal": TuningProfile("minimal", True, False, False, False),
    "standard": TuningProfile("standard", True, True, False, False),
    "strict": TuningProfile("strict", True, True, True, True),
}


@dataclass(frozen=True)
class TuningIssue:
    """A review finding that requires human or agent attention."""
    code: str
    severity: str
    message: str
    line: int | None = None


@dataclass
class TuningReport:
    """Capture original/tuned output and deterministic tuning findings."""
    profile: str
    original: str
    tuned: str
    changes: list[str] = field(default_factory=list)
    issues: list[TuningIssue] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        """Return whether no error-severity findings remain."""
        return not any(issue.severity == "error" for issue in self.issues)

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable summary of this tuning run."""
        return {
            "profile": self.profile,
            "passed": self.passed,
            "changes": list(self.changes),
            "issues": [asdict(issue) for issue in self.issues],
            "original_characters": len(self.original),
            "tuned_characters": len(self.tuned),
        }


def _normalize_whitespace(content: str) -> tuple[str, bool]:
    """Normalize line endings, trailing spaces, and excessive blank lines."""
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in normalized.split("\n")]
    result = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"
    return result, result != content


def _deduplicate_bullets(content: str) -> tuple[str, int]:
    """Remove exact duplicate Markdown bullets within each heading section."""
    output: list[str] = []
    seen: set[tuple[str, str]] = set()
    section = ""
    removed = 0
    for line in content.splitlines():
        heading = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            section = heading.group(1).strip().casefold()
            seen.clear()
            output.append(line)
            continue
        bullet = re.match(r"^(\s*)([-*+] |\d+[.)] )(.*)$", line)
        if bullet:
            key = (section, bullet.group(3).strip().casefold())
            if key in seen:
                removed += 1
                continue
            seen.add(key)
        output.append(line)
    return "\n".join(output).rstrip() + "\n", removed


def tune_markdown(
    content: str,
    *,
    profile: str = "standard",
    required_headings: tuple[str, ...] | list[str] = (),
) -> TuningReport:
    """Conservatively tune Markdown and report unresolved quality gaps.

    The function never invents missing sections, requirements, or evidence.
    It applies deterministic formatting, optionally removes exact duplicate
    bullets, and reports placeholders or missing required headings.

    Args:
        content: Generated Markdown artifact to refine.
        profile: One of minimal, standard, or strict.
        required_headings: Exact heading titles required by the caller.

    Returns:
        TuningReport containing the tuned text, changes, and review findings.

    Raises:
        ValueError: If the profile is unknown or content is not a string.
    """
    if not isinstance(content, str):
        raise ValueError("content must be a string")
    try:
        selected = TUNING_PROFILES[profile]
    except KeyError as exc:
        raise ValueError(f"unknown tuning profile: {profile}") from exc

    tuned = content
    changes: list[str] = []
    issues: list[TuningIssue] = []

    if selected.normalize_whitespace:
        tuned, changed = _normalize_whitespace(tuned)
        if changed:
            changes.append("normalized line endings, trailing whitespace, and blank lines")

    if selected.deduplicate_bullets:
        tuned, removed = _deduplicate_bullets(tuned)
        if removed:
            changes.append(f"removed {removed} exact duplicate bullet(s)")

    headings = {
        match.group(1).strip().casefold()
        for match in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", tuned, re.MULTILINE)
    }
    for required in required_headings:
        if required.strip().casefold() not in headings:
            severity = "error" if selected.fail_on_missing_headings else "warning"
            issues.append(TuningIssue(
                "missing-heading", severity, f"Required heading is missing: {required}"
            ))

    for match in re.finditer(r"\b(TODO|TBD|FIXME)\b", tuned, re.IGNORECASE):
        line = tuned.count("\n", 0, match.start()) + 1
        severity = "error" if selected.fail_on_placeholders else "warning"
        issues.append(TuningIssue(
            "unresolved-placeholder", severity,
            f"Unresolved {match.group(1).upper()} placeholder", line,
        ))

    if not tuned.strip():
        issues.append(TuningIssue("empty-output", "error", "Tuned output is empty"))

    return TuningReport(profile, content, tuned, changes, issues)


class ResultTuner:
    """Reusable facade for applying one tuning policy to generated artifacts."""

    def __init__(
        self, profile: str = "standard",
        required_headings: tuple[str, ...] | list[str] = (),
    ) -> None:
        """Initialize a reusable tuner with a profile and heading contract."""
        if profile not in TUNING_PROFILES:
            raise ValueError(f"unknown tuning profile: {profile}")
        self.profile = profile
        self.required_headings = tuple(required_headings)

    def tune(self, content: str) -> TuningReport:
        """Tune one Markdown result using the configured policy."""
        return tune_markdown(
            content, profile=self.profile, required_headings=self.required_headings
        )
