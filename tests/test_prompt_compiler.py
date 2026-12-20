"""Tests for prompt compilation and reusable workflow blocks."""
import pytest
from intel_planning.prompt_compiler import PromptCompiler
from intel_planning.workflow_blocks import WORKFLOW_BLOCKS, get_workflow_block

def test_compiler_keeps_required_sections_and_omits_optional_context():
    result = PromptCompiler(max_characters=180).compile(
        "Implement a bounded change", context="x" * 500,
        constraints=["Preserve authorization"],
        acceptance=["Unauthorized access remains rejected"],
        verification=["Run focused tests"])
    assert not result.passed
    assert "Preserve authorization" in result.text
    assert "Unauthorized access remains rejected" in result.text
    assert "Verified context" in result.omitted_sections

def test_compiler_rejects_empty_outcome_and_unknown_profile():
    with pytest.raises(ValueError, match="outcome"):
        PromptCompiler().compile(" ")
    with pytest.raises(ValueError, match="unknown prompt profile"):
        PromptCompiler("tiny")

def test_compiler_includes_optional_context_when_budget_allows():
    result = PromptCompiler("comprehensive").compile("Do the work", context="Only verified facts")
    assert result.passed
    assert "Verified context" in result.included_sections

def test_workflow_catalog_has_core_blocks_and_rejects_unknown():
    assert {"investigate-first", "lean-build", "migration", "verify-and-stop"} <= set(WORKFLOW_BLOCKS)
    assert get_workflow_block("deprecation-audit").exit_evidence
    with pytest.raises(KeyError, match="unknown workflow block"):
        get_workflow_block("invented")
