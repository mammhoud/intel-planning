"""Tests for tag validation."""

import pytest
from intel_planning.tags import validate_tags


def test_validate_tags_valid():
    """Valid IP-### tags pass."""
    validate_tags(["IP-001", "IP-002", "IP-999"])


def test_validate_tags_duplicate():
    """Duplicate tags raise ValueError."""
    with pytest.raises(ValueError, match="duplicate tag"):
        validate_tags(["IP-001", "IP-001"])


def test_validate_tags_invalid_format():
    """Invalid tag format raises ValueError."""
    with pytest.raises(ValueError, match="invalid tag"):
        validate_tags(["IP-1", "IP-ABC", "PL-001"])


def test_validate_tags_empty():
    """Empty list passes."""
    validate_tags([])
