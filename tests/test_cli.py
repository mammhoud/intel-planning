"""Focused regression tests for Python CLI mode dispatch."""
from argparse import Namespace
from pathlib import Path

from intel_planning import cli


def make_spec(root: Path) -> Path:
    """Create the minimal spec directory required by CLI mode dispatch."""
    spec = root / "docs" / "plans" / "specs" / "sample-feature"
    spec.mkdir(parents=True)
    (spec / "meta.json").write_text('{"feature":"sample-feature","state":"draft"}')
    return spec


def test_analyze_passes_repository_root_to_discovery(tmp_path, monkeypatch):
    """ANALYZE must pass --repo-root, not the spec directory positionally."""
    make_spec(tmp_path)
    calls = []
    monkeypatch.setattr(cli, "_run_script", lambda name, args: calls.append((name, args)) or 0)
    result = cli.cmd_run_mode(Namespace(spec="sample-feature", mode="ANALYZE", repo_root=str(tmp_path), tag=None))
    assert result == 0
    assert calls == [("discover.py", ["--repo-root", str(tmp_path.resolve())])]


def test_plan_and_design_receive_spec_path(tmp_path, monkeypatch):
    """PLAN and DESIGN delegate using the resolved spec directory."""
    spec = make_spec(tmp_path)
    calls = []
    monkeypatch.setattr(cli, "_run_script", lambda name, args: calls.append((name, args)) or 0)
    common = {"spec": "sample-feature", "repo_root": str(tmp_path), "tag": None}
    assert cli.cmd_run_mode(Namespace(**common, mode="PLAN")) == 0
    assert cli.cmd_run_mode(Namespace(**common, mode="DESIGN")) == 0
    assert calls == [("lint_plan.py", [str(spec.resolve())]), ("project_design.py", [str(spec.resolve())])]


def test_auto_runs_only_discovery_lint_and_design(tmp_path, monkeypatch, capsys):
    """AUTO stops after deterministic planning checks and design generation."""
    make_spec(tmp_path)
    calls = []
    monkeypatch.setattr(cli, "_run_script", lambda name, args: calls.append(name) or 0)
    args = Namespace(spec="sample-feature", mode="AUTO", repo_root=str(tmp_path), tag=None)
    assert cli.cmd_run_mode(args) == 0
    assert calls == ["discover.py", "lint_plan.py", "project_design.py"]
    assert "remain manual" in capsys.readouterr().out


def test_execute_requires_canonical_task_tag(tmp_path, capsys):
    """EXECUTE accepts only PL-### identifiers and never edits files."""
    make_spec(tmp_path)
    common = {"spec": "sample-feature", "mode": "EXECUTE", "repo_root": str(tmp_path)}
    assert cli.cmd_run_mode(Namespace(**common, tag="IP-001")) == 2
    assert "PL-###" in capsys.readouterr().err
    assert cli.cmd_run_mode(Namespace(**common, tag="PL-001")) == 0
    assert "does not edit source files" in capsys.readouterr().out


def test_missing_spec_is_rejected(tmp_path):
    """Unknown specs fail before invoking any repository scripts."""
    args = Namespace(spec="missing", mode="PLAN", repo_root=str(tmp_path), tag=None)
    assert cli.cmd_run_mode(args) == 2
