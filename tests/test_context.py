"""Tests for bounded, recoverable context assembly."""
import pytest
from intel_planning.context import ContextAssembler, ContextItem

def test_required_context_is_never_omitted_even_when_over_budget():
    bundle = ContextAssembler(max_characters=10).assemble([
        ContextItem("contract", "must keep", "api.md", required=True)])
    assert bundle.over_budget
    assert "must keep" in bundle.content

def test_optional_context_is_ranked_and_recoverable():
    bundle = ContextAssembler(max_characters=100).assemble([
        ContextItem("low", "low priority content" * 5, "notes.md", priority=1),
        ContextItem("high", "high priority", "tests/test_api.py", priority=10)])
    assert "high" in bundle.included_keys
    assert "low" not in bundle.included_keys
    assert bundle.retrieve(bundle.omitted_handles[0]) == "low priority content" * 5

def test_duplicate_keys_and_invalid_budget_are_rejected():
    with pytest.raises(ValueError, match="unique"):
        ContextAssembler().assemble([ContextItem("same", "one", "a"),
                                     ContextItem("same", "two", "b")])
    with pytest.raises(ValueError, match="positive"):
        ContextAssembler(0)

def test_context_fingerprint_is_deterministic():
    records = [ContextItem("a", "same", "a.py", required=True)]
    assert ContextAssembler().assemble(records).fingerprint == ContextAssembler().assemble(records).fingerprint
