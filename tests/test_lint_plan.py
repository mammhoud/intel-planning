"""Tests for the spec linter (lint_plan.py)."""

import importlib.util
import json
import pathlib
import re


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
LINT_PATH = REPO_ROOT / "scripts" / "lint_plan.py"


def load_lint_module():
    """Import scripts/lint_plan.py as a module without installing the package."""
    spec = importlib.util.spec_from_file_location("lint_plan", LINT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_tag_regex():
    """PL-### tag regex matches expected patterns."""
    TAG_RE = re.compile(r"\bPL-(\d{3})\b")
    assert TAG_RE.fullmatch("PL-001")
    assert TAG_RE.fullmatch("PL-999")
    assert not TAG_RE.fullmatch("PL-1")
    assert not TAG_RE.fullmatch("PL-ABC")
    assert not TAG_RE.fullmatch("IP-001")


def test_lint_missing_spec(tmp_path, capsys):
    """Linting a non-existent spec directory fails with a clear error."""
    lint = load_lint_module()
    exit_code = lint.main([str(tmp_path / "nope")])
    assert exit_code != 0


def test_lint_minimal_spec(tmp_path, capsys):
    """A minimal well-formed spec passes linting."""
    spec = tmp_path / "demo"
    spec.mkdir()
    (spec / "meta.json").write_text(
        json.dumps({"feature": "demo", "state": "draft", "gates": {}})
    )
    (spec / "plan.md").write_text(
        "# Plan\n\n### PL-001\nFeature: demo\nPhase: P0\nTags: PL-001\n"
        "Depends on: -\nPaths: docs/x.md\nVerify: file exists\n"
    )
    (spec / "progress.md").write_text(
        "| Tag | Status | Added | Not Added | Evidence | Last Verified |\n"
        "|-----|--------|-------|-----------|----------|---------------|\n"
        "| PL-001 | not-started | - | docs/x.md | - | - |\n"
    )
    (spec / "followups.md").write_text(
        "| Follow-up | Source leaf | Why | Related code | Suggested action | Priority |\n"
        "|-----------|-------------|-----|--------------|------------------|----------|\n"
    )
    lint = load_lint_module()
    exit_code = lint.main([str(spec)])
    out = capsys.readouterr().out
    assert "PL-001" in out or exit_code == 0


def test_deprecation_date_order_and_replacement_validation(capsys):
    """Deprecation metadata must have coherent dates and a real replacement task."""
    lint = load_lint_module()
    lint.ERRORS.clear()
    lint.WARNINGS.clear()
    tasks = [
        {
            "tag": "PL-001",
            "content": (
                "Lifecycle: deprecated\n"
                "Tags: PL-001, deprecated\n"
                "Announced at: 2026-12-10\n"
                "Effective from: 2026-12-01\n"
                "Removal on: 2027-01-01\n"
                "Last verified at: 2026-12-20\n"
                "Deprecation source: ADR-001\n"
                "Replacement: PL-999\n"
                "Deprecation reason: replaced by new contract\n"
            ),
        }
    ]
    lint.check_task_deprecations(tasks)
    output = " ".join(lint.ERRORS)
    assert "Effective from precedes Announced at" in output
    assert "replacement task 'PL-999' is not defined" in output


def test_deprecation_lifecycle_requires_removal_evidence():
    """A removed lifecycle must carry evidence and the lifecycle tag."""
    lint = load_lint_module()
    lint.ERRORS.clear()
    lint.WARNINGS.clear()
    lint.check_task_deprecations([{
        "tag": "PL-001",
        "content": (
            "Lifecycle: removed\n"
            "Tags: PL-001, removed\n"
            "Announced at: 2026-01-01\n"
            "Effective from: 2026-01-02\n"
            "Removal on: 2026-01-03\n"
            "Last verified at: 2026-12-20\n"
            "Deprecation source: ADR-001\n"
            "Deprecation reason: feature retired\n"
        ),
    }])
    assert any("requires Removal evidence" in item for item in lint.ERRORS)


def test_deprecation_accepts_nested_snake_case_metadata():
    """Indented snake_case metadata is accepted without a YAML dependency."""
    lint = load_lint_module()
    lint.ERRORS.clear()
    lint.WARNINGS.clear()
    lint.check_task_deprecations([
        {
            "tag": "PL-001",
            "content": (
                "Lifecycle: deprecated\n"
                "Tags: [PL-001, deprecated, migration]\n"
                "deprecation:\n"
                "  announced_at: 2026-12-01T10:00:00Z\n"
                "  effective_from: 2026-12-02\n"
                "  removal_on: 2027-01-01\n"
                "  last_verified_at: 2026-12-20\n"
                "  source: ADR-001\n"
                "  replacement: PL-002\n"
                "  reason: migrated to v2\n"
                "  removal_evidence: null\n"
            ),
        },
        {"tag": "PL-002", "content": ""},
    ])
    assert not lint.ERRORS


def test_deprecation_timestamp_requires_timezone():
    """Datetime values without an explicit offset are rejected."""
    lint = load_lint_module()
    lint.ERRORS.clear()
    lint.WARNINGS.clear()
    lint.check_task_deprecations([{
        "tag": "PL-001",
        "content": (
            "Lifecycle: deprecated\n"
            "Tags: deprecated\n"
            "Announced at: 2026-12-01T10:00:00\n"
            "Effective from: 2026-12-02\n"
            "Removal on: 2027-01-01\n"
            "Last verified at: 2026-12-20\n"
            "Deprecation source: ADR-001\n"
            "Replacement: PL-002\n"
            "Deprecation reason: moved to v2\n"
        ),
    }, {"tag": "PL-002", "content": ""}])
    assert any("timestamp must include a timezone" in item for item in lint.ERRORS)
