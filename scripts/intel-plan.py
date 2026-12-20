#!/usr/bin/env python3
"""intel-plan.py — Orchestrator: INTAKE, status, run-mode delegation.

Delegates to spec-plan-docs scripts:
  discover.py, skills_probe.py, tags.py, lint_plan.py, project_design.py
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import spec_root, find_docs_root, find_skills_installed  # noqa: E402


def spec_list(repo_root: Path) -> list[Path]:
    """List all spec directories under docs/plans/specs/."""
    root = spec_root(repo_root)
    if not root.is_dir():
        return []
    return sorted([d for d in root.iterdir() if d.is_dir() and d.name != "_learning-log"])


def spec_state(spec_dir: Path) -> str:
    meta = spec_dir / "meta.json"
    if not meta.is_file():
        return "unknown"
    try:
        return json.loads(meta.read_text()).get("state", "unknown")
    except json.JSONDecodeError:
        return "invalid"


def progress_summary(repo_root: Path) -> dict:
    """Aggregate progress across all specs."""
    specs = spec_list(repo_root)
    states: dict[str, int] = {}
    total_tags = 0
    done_tags = 0
    for s in specs:
        st = spec_state(s)
        states[st] = states.get(st, 0) + 1
        prog = s / "progress.md"
        if prog.is_file():
            text = prog.read_text()
            import re

            tags = re.findall(r"PL-(\d{3})", text)
            total_tags += len(tags)
            done = text.count("| done |")
            done_tags += done
    return {
        "specs": len(specs),
        "states": states,
        "total_tags_in_progress": total_tags,
        "done_tags": done_tags,
    }


def run_script(script_name: str, args: list[str], cwd: Path | None = None) -> int:
    """Run a skill script and return its exit code."""
    scripts_dir = Path(__file__).resolve().parent
    script_path = scripts_dir / script_name
    if not script_path.is_file():
        print(f"Error: script not found: {script_path}", file=sys.stderr)
        return 1
    result = subprocess.run([sys.executable, str(script_path)] + args, cwd=cwd)
    return result.returncode


def cmd_intake(args: argparse.Namespace) -> int:
    print(f"# Intel Planning Intake: {args.name}")
    print(f"Goal: {args.goal}")
    print("")
    print("Next: intel-planning PLAN feature=<slug> name=\"<name>\"")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    summary = progress_summary(repo_root)
    print("# Intel Planning — Execution Status")
    print("")
    print(f"Total specs: {summary['specs']}")
    print(f"States: {summary['states']}")
    print(f"Total PL-### tags in progress: {summary['total_tags_in_progress']}")
    print(f"Tags marked done: {summary['done_tags']}")
    print("")
    for s in spec_list(repo_root):
        print(f"  {s.relative_to(repo_root)} — state: {spec_state(s)}")
    return 0


def cmd_run_mode(args: argparse.Namespace) -> int:
    """Run a spec-plan-docs mode on a spec by delegating to the appropriate script."""
    spec = args.spec
    mode = args.mode.upper()

    # Resolve spec directory
    spec_dir = Path(spec).resolve()
    if not spec_dir.is_dir():
        alt = spec_root(Path.cwd()) / spec
        if alt.is_dir():
            spec_dir = alt
        else:
            print(f"Error: spec directory not found: {spec}")
            return 1

    # Map modes to scripts
    if mode == "ANALYZE":
        return run_script("discover.py", ["--repo-root", str(spec_dir.parent.parent.parent)])
    elif mode == "PLAN":
        return run_script("lint_plan.py", [str(spec_dir)])
    elif mode == "DESIGN":
        return run_script("project_design.py", [str(spec_dir)])
    elif mode == "EXECUTE":
        if not args.tag:
            print("Error: --tag is required for EXECUTE mode", file=sys.stderr)
            return 1
        print(f"Execute tag {args.tag} on spec {spec}")
        print("Update progress.md with Added/Not Added for the tag")
        return 0
    elif mode == "DOCUMENT":
        print(f"Document mode for spec {spec}")
        print("Refactor plan into project documentation per docs-impact.md")
        return 0
    elif mode == "FOLLOWUP":
        print(f"Follow-up mode for spec {spec}")
        print("Record leaf-task follow-ups in followups.md")
        return 0
    elif mode == "CLOSE":
        print(f"Close mode for spec {spec}")
        print("Update meta.json to done, append _learning-log.md, archive spec")
        return 0
    elif mode == "REFINE":
        print(f"Refine mode for spec {spec}")
        print("Enhance plan.md and re-run lint_plan.py")
        return run_script("lint_plan.py", [str(spec_dir)])
    elif mode == "AUTO":
        print(f"AUTO mode for spec {spec}")
        print("Running full pipeline: ANALYZE → PLAN → DESIGN → EXECUTE → DOCUMENT → FOLLOWUP → CLOSE")
        # Run discover
        rc = run_script("discover.py", ["--repo-root", str(spec_dir.parent.parent.parent)])
        if rc != 0:
            return rc
        # Run lint
        rc = run_script("lint_plan.py", [str(spec_dir)])
        if rc != 0:
            return rc
        # Run project design
        rc = run_script("project_design.py", [str(spec_dir)])
        if rc != 0:
            return rc
        print("AUTO pipeline complete. Review output and approve before EXECUTE.")
        return 0
    else:
        print(f"Unknown mode: {mode}", file=sys.stderr)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="intel-planning orchestrator")
    sub = parser.add_subparsers(dest="command", required=True)

    p_intake = sub.add_parser("intake", help="Create a feature brief")
    p_intake.add_argument("--name", required=True)
    p_intake.add_argument("--goal", required=True)
    p_intake.add_argument("--repo-root", default=".")

    p_status = sub.add_parser("status", help="Show execution status across all specs")
    p_status.add_argument("--repo-root", default=".")

    p_run = sub.add_parser("run-mode", help="Run a spec-plan-docs mode on a spec")
    p_run.add_argument("--spec", required=True)
    p_run.add_argument(
        "--mode",
        required=True,
        choices=[
            "ANALYZE",
            "PLAN",
            "DESIGN",
            "EXECUTE",
            "DOCUMENT",
            "FOLLOWUP",
            "CLOSE",
            "REFINE",
            "AUTO",
        ],
    )
    p_run.add_argument("--tag", help="PL-### tag for EXECUTE mode")
    p_run.add_argument("--repo-root", default=".")

    args = parser.parse_args()
    repo_root = Path(args.repo_root).resolve()

    if args.command == "intake":
        return cmd_intake(args)
    if args.command == "status":
        return cmd_status(args)
    if args.command == "run-mode":
        return cmd_run_mode(args)

    return 0


if __name__ == "__main__":
    sys.exit(main())
