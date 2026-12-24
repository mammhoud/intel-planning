"""Tests for one-file visual report generation."""
from intel_planning.visual_report import prepare_report, render_report


def sample():
    return {"project": {"name": "Demo Project", "repository": "org/demo"},
            "summary": {"description": "A report fixture"},
            "tasks": [{"id": "PL-001", "title": "Discover", "status": "done", "duration": 2},
                      {"id": "PL-002", "title": "Implement", "status": "in-progress",
                       "depends_on": ["PL-001"], "risk": "medium", "duration": 3}],
            "requirements": [{"id": "REQ-001", "title": "Traceability"}],
            "risks": [{"id": "R-1", "severity": "medium", "title": "Schedule"}],
            "evidence": [{"id": "EV-1", "path": "tests/test_demo.py"}]}


def test_prepare_report_computes_metrics_and_graph():
    result = prepare_report(sample())
    assert result["metrics"]["tasks_total"] == 2
    assert result["metrics"]["tasks_completed"] == 1
    assert result["graph"]["analysis"]["critical_path"] == ["PL-001", "PL-002"]
    assert result["graph"]["analysis"]["engine_views"]["dependency"]["edges"] == 1


def test_report_is_a_single_html_document_with_embedded_data():
    result = render_report(sample(), use_cdn=False)
    assert result.startswith("<!doctype html>")
    assert result.count("<html") == 1
    assert "Demo Project" in result and "PL-001" in result
    assert "__REPORT_DATA__" not in result and "__CDN_ENABLED__" not in result


def test_report_escapes_script_termination_in_untrusted_payload():
    payload = sample()
    payload["summary"]["description"] = "</script><script>alert(1)</script>"
    result = render_report(payload, use_cdn=False)
    assert "</script><script>alert(1)</script>" not in result


def test_report_includes_deterministic_optimization_signals():
    """Report insights flag cycles, blockers, and unlinked requirements."""
    payload = sample()
    payload["tasks"][1]["status"] = "blocked"
    payload["requirements"][0].pop("title")
    result = prepare_report(payload)
    titles = [item["title"] for item in result["insights"]]
    assert any("blocked" in title for title in titles)
    assert any("traceability" in title for title in titles)


def test_report_surfaces_adaptive_integrity_failure_and_review_patterns():
    """The visual report must not hide a corrupt learning ledger."""
    payload = sample()
    payload["adaptive"] = {
        "integrity": {"valid": False, "error": "record hash mismatch"},
        "metrics": {"reviewed_tasks": 4, "rework_rate": 0.5},
        "patterns": [{
            "workflow": "BUG", "focus": "security", "samples": 4,
            "failure_or_rework_rate": 0.75,
            "recommendation": "Review security focus trigger rules.",
        }],
    }
    result = prepare_report(payload)
    titles = [item["title"] for item in result["insights"]]
    assert "Adaptive learning ledger integrity failure" in titles
    assert any("Recurring selection pattern" in title for title in titles)
    html = render_report(payload, use_cdn=False)
    assert "Adaptive learning" in html
    assert "record hash mismatch" in html



def test_report_uses_cdn_compatible_daisyui_and_disables_all_external_assets():
    """CDN reports use daisyUI CSS; offline reports remain fully local."""
    online = render_report(sample(), use_cdn=True)
    offline = render_report(sample(), use_cdn=False)
    assert "cdn.jsdelivr.net/npm/daisyui@5/daisyui.css" in online
    assert "cdn.jsdelivr.net/npm/daisyui@5/themes.css" in online
    assert "cdn.jsdelivr.net/npm/@tailwindcss/browser@4" in online
    assert "badge badge-sm badge-outline" in online
    assert "preline@" not in online
    assert "daisyui.css" not in offline
    assert "tailwindcss/browser" not in offline
    assert "chart.umd" not in offline



def test_cli_report_auto_loads_and_validates_adaptive_ledger(tmp_path):
    """Repository reports include the verified adaptive ledger without manual JSON wiring."""
    from argparse import Namespace

    from intel_planning.adaptive import AdaptivePlanningController
    from intel_planning.cli import cmd_report
    from intel_planning.selector import SelectionRequest

    root = tmp_path / "demo-repository"
    ledger = root / ".intel-planning" / "adaptive-learning.jsonl"
    controller = AdaptivePlanningController(ledger)
    selection = controller.select(SelectionRequest(task="Fix API bug"))
    controller.record_outcome(
        "PL-CLI-001", selection,
        task_success=True, rework_count=0,
        evidence="reviewed CI and selection evidence",
        reviewed=True,
        expected_focus=selection.focus,
        expected_lenses=selection.lenses,
        expected_workflow=selection.workflow,
    )
    output = tmp_path / "report.html"
    args = Namespace(
        repo_root=str(root), input=None, output=str(output),
        title=None, template=None, no_cdn=True,
    )
    assert cmd_report(args) == 0
    report = output.read_text(encoding="utf-8")
    assert "Adaptive learning" in report
    assert '"selection_accuracy":1.0' in report
    assert '"reviewed_tasks":1' in report
    assert "Ledger verified" in report
