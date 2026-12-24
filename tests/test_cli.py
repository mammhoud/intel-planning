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


def test_update_already_up_to_date(tmp_path, monkeypatch):
    """Update returns 0 and prints up-to-date when local equals remote."""
    skill = tmp_path / "skill"
    (skill / ".git").mkdir(parents=True)
    calls = []

    def run(argv, **kwargs):
        calls.append(argv)
        if argv[1] == "remote":
            return type("R", (), {"returncode": 0, "stdout": "origin\n", "stderr": ""})()
        if argv[1:3] == ["rev-parse", "HEAD"]:
            return type("R", (), {"returncode": 0, "stdout": "abc123\n", "stderr": ""})()
        if argv[1:3] == ["rev-parse", "origin/main"]:
            return type("R", (), {"returncode": 0, "stdout": "abc123\n", "stderr": ""})()
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    monkeypatch.setattr(cli, "shutil", __import__("shutil"))
    monkeypatch.setattr(cli, "subprocess", type("S", (), {"run": staticmethod(run)})())
    result = cli.cmd_update(Namespace(skill_dir=str(skill), repo="origin"))
    assert result == 0
    assert any(v[1:3] == ["fetch", "origin"] for v in calls)


def test_update_fast_forwards_when_behind(tmp_path, monkeypatch):
    """Update fast-forwards when local is strictly behind remote."""
    skill = tmp_path / "skill"
    (skill / ".git").mkdir(parents=True)
    calls = []
    state = {"step": 0}

    def run(argv, **kwargs):
        calls.append(argv)
        a, b = argv[1], argv[2] if len(argv) > 2 else None
        if a == "remote":
            return type("R", (), {"returncode": 0, "stdout": "origin\n", "stderr": ""})()
        if a == "fetch":
            return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()
        if a == "rev-parse" and b == "HEAD":
            if state.get("merged"):
                return type("R", (), {"returncode": 0, "stdout": "remote000\n", "stderr": ""})()
            return type("R", (), {"returncode": 0, "stdout": "local000\n", "stderr": ""})()
        if a == "rev-parse" and b == "origin/main":
            return type("R", (), {"returncode": 0, "stdout": "remote000\n", "stderr": ""})()
        if a == "merge-base":
            return type("R", (), {"returncode": 0, "stdout": "local000\n", "stderr": ""})()
        if a == "merge" and "--ff-only" in argv:
            state["merged"] = True
            return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    monkeypatch.setattr(cli, "shutil", __import__("shutil"))
    monkeypatch.setattr(cli, "subprocess", type("S", (), {"run": staticmethod(run)})())
    result = cli.cmd_update(Namespace(skill_dir=str(skill), repo="origin"))
    assert result == 0
    assert state.get("merged") is True


def test_update_refuses_diverged(tmp_path, monkeypatch, capsys):
    """Update refuses when local and remote have diverged."""
    skill = tmp_path / "skill"
    (skill / ".git").mkdir(parents=True)

    def run(argv, **kwargs):
        if argv[1] == "remote":
            return type("R", (), {"returncode": 0, "stdout": "origin\n", "stderr": ""})()
        if argv[1:3] == ["fetch", "origin"]:
            return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()
        if argv[1:3] == ["rev-parse", "HEAD"]:
            return type("R", (), {"returncode": 0, "stdout": "local000\n", "stderr": ""})()
        if argv[1:3] == ["rev-parse", "origin/main"]:
            return type("R", (), {"returncode": 0, "stdout": "remote000\n", "stderr": ""})()
        if argv[1] == "merge-base":
            return type("R", (), {"returncode": 0, "stdout": "base000\n", "stderr": ""})()
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    monkeypatch.setattr(cli, "shutil", __import__("shutil"))
    monkeypatch.setattr(cli, "subprocess", type("S", (), {"run": staticmethod(run)})())
    result = cli.cmd_update(Namespace(skill_dir=str(skill), repo="origin"))
    assert result == 2
    assert "diverged" in capsys.readouterr().err


def test_report_cli_generates_one_html_artifact(tmp_path):
    """The report command writes a single HTML file from JSON input."""
    import json
    from argparse import Namespace

    source = tmp_path / "analysis.json"
    output = tmp_path / "reports" / "analysis.html"
    source.write_text(json.dumps({
        "project": {"name": "CLI Demo"},
        "tasks": [{"id": "PL-001", "title": "Inspect", "status": "done"}],
    }), encoding="utf-8")
    args = Namespace(input=str(source), repo_root=str(tmp_path), output=str(output),
                     title=None, template=None, no_cdn=True)
    assert cli.cmd_report(args) == 0
    content = output.read_text(encoding="utf-8")
    assert content.startswith("<!doctype html>")
    assert "CLI Demo" in content
    assert "PL-001" in content


def test_report_cli_rejects_non_object_json(tmp_path, capsys):
    """Malformed report contracts fail with a useful CLI error."""
    import json
    from argparse import Namespace

    source = tmp_path / "invalid.json"
    source.write_text(json.dumps(["not", "an", "object"]), encoding="utf-8")
    args = Namespace(input=str(source), repo_root=str(tmp_path),
                     output=str(tmp_path / "bad.html"), title=None, template=None, no_cdn=True)
    assert cli.cmd_report(args) == 2
    assert "JSON object" in capsys.readouterr().err


def test_report_cli_discovers_adaptive_ledger_and_embeds_metrics(tmp_path):
    """Repository reports automatically surface a verified adaptive history."""
    from argparse import Namespace
    from intel_planning.adaptive import AdaptivePlanningController
    from intel_planning.selector import SelectionRequest

    controller = AdaptivePlanningController(tmp_path / ".intel-planning" / "adaptive-learning.jsonl")
    selection = controller.select(SelectionRequest(task="Fix API bug"))
    controller.record_outcome(
        "PL-001", selection, task_success=True, rework_count=0,
        evidence="reviewed CI run", reviewed=True,
        expected_focus=selection.focus, expected_lenses=selection.lenses,
        expected_workflow=selection.workflow,
    )
    output = tmp_path / "adaptive-report.html"
    args = Namespace(input=None, repo_root=str(tmp_path), output=str(output),
                     title=None, template=None, no_cdn=True)
    assert cli.cmd_report(args) == 0
    rendered = output.read_text(encoding="utf-8")
    assert "Adaptive learning" in rendered
    assert "Ledger verified" in rendered
    assert '"reviewed_tasks":1' in rendered
