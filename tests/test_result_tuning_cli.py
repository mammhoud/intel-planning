"""CLI tests for the result-tuning command."""
import json
from argparse import Namespace

from intel_planning.cli import cmd_tune


def test_cli_writes_tuned_sibling_and_json_report(tmp_path):
    source = tmp_path / "plan.md"
    source.write_text("# Plan\r\n\r\n- Task\r\n- Task\r\n", encoding="utf-8")
    report_path = tmp_path / "report.json"
    args = Namespace(
        input=str(source),
        output=None,
        profile="standard",
        require_heading=[],
        report=str(report_path),
    )

    assert cmd_tune(args) == 0
    assert source.read_text(encoding="utf-8") == "# Plan\r\n\r\n- Task\r\n- Task\r\n"
    tuned = tmp_path / "plan.tuned.md"
    assert tuned.read_text(encoding="utf-8") == "# Plan\n\n- Task\n"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["passed"] is True
    assert report["changes"]


def test_cli_returns_nonzero_for_strict_quality_errors(tmp_path):
    source = tmp_path / "plan.md"
    source.write_text("# Draft\n\nTODO: finish", encoding="utf-8")
    args = Namespace(
        input=str(source),
        output=str(tmp_path / "out.md"),
        profile="strict",
        require_heading=["Verification"],
        report=None,
    )

    assert cmd_tune(args) == 1
