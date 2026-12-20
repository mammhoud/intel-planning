"""Tests for predictive forecasts."""

import pytest
from intel_planning.predictive import forecast


def test_forecast_existing_paths(tmp_path):
    """All paths exist -> medium confidence."""
    (tmp_path / "existing.md").write_text("content")

    report = forecast(str(tmp_path), "test-feature", ["existing.md"])
    assert report.feature == "test-feature"
    assert report.confidence == "medium"
    assert "Existing path: existing.md" in report.evidence
    assert report.missing_paths == () if hasattr(report, "missing_paths") else True


def test_forecast_missing_paths(tmp_path):
    """Some paths missing -> low confidence."""
    report = forecast(str(tmp_path), "test-feature", ["missing.md"])
    assert report.confidence == "low"
    assert "Requested but not found: missing.md" in report.evidence


def test_forecast_path_escapes_root(tmp_path):
    """Path escaping root raises ValueError."""
    with pytest.raises(ValueError, match="path escapes root"):
        forecast(str(tmp_path), "test", ["../outside.md"])


def test_forecast_empty_paths(tmp_path):
    """No paths -> low confidence."""
    report = forecast(str(tmp_path), "test-feature", [])
    assert report.confidence == "low"
    assert report.paths == ()


def test_forecast_render(tmp_path):
    """render() produces markdown with all sections."""
    report = forecast(str(tmp_path), "test-feature", [])
    rendered = report.render()
    assert "# Predictive report: test-feature" in rendered
    assert "**Confidence:** low" in rendered
    assert "## Paths" in rendered
    assert "## Evidence" in rendered
    assert "## Risks" in rendered
    assert "## Suggested tests" in rendered
    assert "> Heuristic forecast only" in rendered
