"""Release integrity tests for skills, configuration, benchmarks, and assets."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from scripts.validate_benchmarks import validate_file

ROOT = Path(__file__).resolve().parents[1]


def test_bundled_skill_matches_canonical_skill():
    """Keep the distributed skill byte-for-byte synchronized."""
    assert (ROOT / "SKILL.md").read_bytes() == (ROOT / "packages/opencode-plugin/skills/intel-planning/SKILL.md").read_bytes()


def test_configuration_example_validates_against_schema():
    """Ensure the copy-ready config example conforms to its schema."""
    schema = json.loads((ROOT / "assets/spec-plan.config.schema.json").read_text())
    example = json.loads((ROOT / "assets/spec-plan.config.example.json").read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(example)


def test_svg_assets_have_accessible_title_and_description():
    """Require title and description metadata on each repository SVG."""
    assets = list((ROOT / "assets").rglob("*.svg")) + list((ROOT / "docs/assets").rglob("*.svg"))
    assert assets
    for path in assets:
        content = path.read_text(encoding="utf-8")
        assert "<title" in content, f"Missing title in {path}"
        assert "<desc" in content, f"Missing description in {path}"


def test_benchmark_schema_and_jsonl_validation(tmp_path):
    """Validate representative schema data without committing fake measurements."""
    schema_path = ROOT / "schemas/benchmark-run.schema.json"
    schema = json.loads(schema_path.read_text())
    Draft202012Validator.check_schema(schema)
    record = {
        "schema_version": "1.0", "run_id": "test-001",
        "recorded_at": "2026-12-20T12:00:00Z", "repository": "owner/repo",
        "commit": "abcdef1234567", "feature": "example", "profile": "standard",
        "model": "provider/model", "tokens": {"input": 10, "output": 5, "total": 15},
        "requirements": {"in_scope": 2, "verified": 1},
        "tasks": {"planned": 2, "verified": 1, "reopened": 0},
        "blockers": {"release_blocking": 0},
        "tests": {"executed": 3, "passed": 3, "failed": 0},
        "elapsed_seconds": 10.5, "tool_calls": 4
    }
    path = tmp_path / "runs.jsonl"
    path.write_text(json.dumps(record) + "\n")
    assert validate_file(path, schema_path) == []
    path.write_text('{"bad": true}\n')
    assert validate_file(path, schema_path)


def test_intelligence_docs_document_real_probe_flags():
    """Keep documented skill probe flags aligned with its parser source."""
    docs = (ROOT / "docs/intelligence.md").read_text()
    source = (ROOT / "scripts/skills_probe.py").read_text()
    for flag in ("--feature", "--name", "--domain", "--repo-root", "--output", "--skills-dir", "--limit"):
        assert flag in docs and flag in source
