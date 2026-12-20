"""Tests for deterministic result tuning."""
import pytest

from intel_planning.result_tuning import ResultTuner, tune_markdown


def test_standard_tuning_normalizes_and_deduplicates_bullets():
    report = tune_markdown("# Plan\r\n\r\n- Inspect\r\n- Inspect\r\n\r\n\r\nDone")
    assert report.passed
    assert report.tuned == "# Plan\n\n- Inspect\n\nDone\n"
    assert any("duplicate bullet" in item for item in report.changes)


def test_strict_tuning_fails_on_missing_headings_and_placeholders():
    report = tune_markdown(
        "# Plan\n\nTODO: add tests",
        profile="strict",
        required_headings=["Risks", "Verification"],
    )
    assert not report.passed
    assert {issue.code for issue in report.issues} == {
        "missing-heading", "unresolved-placeholder"
    }


def test_minimal_tuning_preserves_duplicate_bullets_and_warns():
    report = tune_markdown("- Same\n- Same\nTBD", profile="minimal")
    assert report.passed
    assert report.tuned.count("- Same") == 2
    assert report.issues[0].severity == "warning"


def test_result_tuner_reusable_facade():
    tuner = ResultTuner("strict", required_headings=["Summary"])
    report = tuner.tune("# Summary\n\nReady")
    assert report.passed
    assert report.to_dict()["profile"] == "strict"


def test_unknown_profile_is_rejected():
    with pytest.raises(ValueError, match="unknown tuning profile"):
        tune_markdown("content", profile="magic")
