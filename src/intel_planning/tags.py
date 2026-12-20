"""Validation helpers for stable task identifiers."""
import re


def validate_tags(tags: list[str]) -> None:
    """Reject malformed or duplicate Intel Planning task IDs."""
    seen = set()
    for tag in tags:
        if not re.fullmatch(r"IP-\d{3,}", tag):
            raise ValueError(f"invalid tag: {tag}")
        if tag in seen:
            raise ValueError(f"duplicate tag: {tag}")
        seen.add(tag)
