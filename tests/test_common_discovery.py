"""Regression tests for root-aware skill discovery."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_common():
    """Load the shared script helpers without installing the package."""
    path = ROOT / "scripts" / "_common.py"
    spec = spec_from_file_location("intel_planning_common_test", path)
    module = module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_explicit_root_skill_directory_is_discovered(tmp_path):
    """A supplied skill directory is valid even when SKILL.md is at its root."""
    (tmp_path / "SKILL.md").write_text("# Root skill\n", encoding="utf-8")
    assert load_common().find_skills_installed(tmp_path) == [tmp_path.resolve()]


def test_skill_collection_discovers_child_skills(tmp_path):
    """A collection root returns direct child skills only."""
    child = tmp_path / "child-skill"
    child.mkdir()
    (child / "SKILL.md").write_text("# Child skill\n", encoding="utf-8")
    assert load_common().find_skills_installed(tmp_path) == [child.resolve()]


def test_skill_discovery_does_not_recurse_into_unrelated_nested_dirs(tmp_path):
    """Nested skill directories are not silently treated as direct installations."""
    nested = tmp_path / "project" / "nested-skill"
    nested.mkdir(parents=True)
    (nested / "SKILL.md").write_text("# Nested skill\n", encoding="utf-8")
    assert load_common().find_skills_installed(tmp_path) == []
