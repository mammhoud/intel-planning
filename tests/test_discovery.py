"""Tests for skill discovery."""

import pytest
from intel_planning.discovery import discover_skills


def test_discover_skills_empty_root(tmp_path):
    """No SKILL.md files found returns empty list."""
    result = discover_skills([str(tmp_path)])
    assert result == []


def test_discover_skills_single_skill(tmp_path):
    """Finding one SKILL.md returns it with token overlap."""
    skill_dir = tmp_path / "my-skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("# My Skill\nDocumentation writing for agents.\n")

    result = discover_skills([str(tmp_path)], query="documentation writing")
    assert len(result) == 1
    assert result[0]["name"] == "my-skill"
    assert result[0]["score"] > 0
    assert "documentation" in result[0]["matched_terms"]
    assert "writing" in result[0]["matched_terms"]


def test_discover_skills_no_match(tmp_path):
    """Query with no matching terms returns score 0."""
    skill_dir = tmp_path / "azure-skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("# Azure Skill\nCloud deployment tools.\n")

    result = discover_skills([str(tmp_path)], query="documentation writing")
    assert len(result) == 1
    assert result[0]["score"] == 0.0
    assert result[0]["matched_terms"] == []


def test_discover_skills_sorted_by_score(tmp_path):
    """Results are sorted by relevance score descending."""
    skill_a = tmp_path / "skill-a"
    skill_a.mkdir()
    (skill_a / "SKILL.md").write_text("# Skill A\nDocumentation and planning tools.\n")

    skill_b = tmp_path / "skill-b"
    skill_b.mkdir()
    (skill_b / "SKILL.md").write_text("# Skill B\nAzure cloud deployment.\n")

    result = discover_skills([str(tmp_path)], query="documentation")
    assert len(result) == 2
    assert result[0]["name"] == "skill-a"
    assert result[0]["score"] > result[1]["score"]


def test_discover_skills_dedupes_by_path(tmp_path):
    """Same SKILL.md reached via different roots is returned once."""
    skill_dir = tmp_path / "shared-skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("# Shared Skill\nDocumentation.\n")

    result = discover_skills([str(tmp_path), str(tmp_path)], query="documentation")
    assert len(result) == 1


def test_discover_skills_skips_non_dirs(tmp_path):
    """Non-existent or file roots are skipped gracefully."""
    result = discover_skills([str(tmp_path / "nonexistent"), str(tmp_path)])
    assert result == []
