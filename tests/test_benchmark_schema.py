"""Tests for backward-compatible benchmark schema extensions."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


SCHEMA = Path(__file__).resolve().parents[1] / "schemas" / "benchmark-run.schema.json"


def valid_record():
    """Return a minimal valid v1.0 record using explicit test fixture values."""
    return {
        "schema_version": "1.0",
        "run_id": "fixture-001",
        "recorded_at": "2026-12-21T10:00:00Z",
        "repository": "example/project",
        "commit": "abcdef1234567",
        "feature": "fixture",
        "profile": "standard",
        "model": "test-model",
        "tokens": {"input": 10, "output": 5, "total": 15},
        "requirements": {"in_scope": 2, "verified": 2},
        "tasks": {"planned": 1, "verified": 1, "reopened": 0},
        "blockers": {"release_blocking": 0},
        "tests": {"executed": 2, "passed": 2, "failed": 0},
        "elapsed_seconds": 1.2,
        "tool_calls": 3,
    }


def test_v1_record_remains_valid_without_optional_metrics():
    """Keep existing benchmark records valid after schema extension."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(valid_record())


def test_extended_quality_cost_and_recovery_metrics_validate():
    """Accept optional measured dimensions without requiring historical backfill."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    record = valid_record()
    record.update({
        "context": {"inspected_bytes": 4000, "included_bytes": 1200,
                    "omitted_bytes": 2800, "recovered_items": 1},
        "quality": {"coverage_percent": 100, "regressions": 0,
                    "escaped_defects": 0, "rework_iterations": 0},
        "cost": {"provider_cost_usd": 0.01, "measurement": "measured"},
        "cache": {"input_read_tokens": 20, "input_write_tokens": 5, "cache_busts": 0},
        "recovery": {"requested": 1, "restored": 1, "failures": 0},
        "execution": "agent",
        "tags": ["baseline", "context:compact"],
    })
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(record)


def test_invalid_negative_cost_and_unknown_measurement_are_rejected():
    """Reject impossible cost values and unrecognized measurement labels."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    record = valid_record()
    record["cost"] = {"provider_cost_usd": -1, "measurement": "guessed"}
    assert list(validator.iter_errors(record))
