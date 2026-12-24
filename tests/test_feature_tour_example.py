"""Regression coverage for the committed visual report feature-tour example."""
import json
from pathlib import Path

from intel_planning.visual_report import prepare_report, render_report


def test_feature_tour_payload_renders_every_major_report_surface():
    """Keep the published sample payload valid and representative of all report sections."""
    root = Path(__file__).resolve().parents[1]
    payload = json.loads((root / "examples" / "feature-tour-analysis.json").read_text(encoding="utf-8"))
    prepared = prepare_report(payload)
    report = render_report(payload, use_cdn=False)

    assert prepared["metrics"]["tasks_total"] == 6
    assert prepared["graph"]["analysis"]["is_dag"] is True
    assert set(prepared["graph"]["analysis"]["engine_views"]) == {
        "dependency", "impact", "execution", "risk", "evidence"
    }
    assert prepared["adaptive"]["integrity"]["valid"] is True
    assert len(prepared["adaptive"]["patterns"]) == 2
    assert "Executive overview" in report
    assert "Adaptive learning" in report
    assert "Graph intelligence" in report
    assert "Requirements traceability" in report
    assert "Risk register" in report
    assert "Evidence register" in report
    assert "Spec portfolio" in report
    assert "PL-006" in report
    assert "__REPORT_DATA__" not in report
