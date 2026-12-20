#!/usr/bin/env python3
"""intel-planning orchestrator — coordinates spec-plan-docs across features.

Provides:
- INTAKE: feature brief creation
- Execution of spec-plan-docs modes (ANALYZE, PLAN, DESIGN, EXECUTE, DOCUMENT, FOLLOWUP, CLOSE)
- Execution tracking across all active specs
- Progress summary report
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".agents" / "skills" / "spec-plan-docs" / "scripts"))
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
            # Count PL-### tags in progress.md
            import re
            tags = re.findall(r"PL-(\d{3})", text)
            total_tags += len(tags)
            # "done" status rows
            done = text.count("| done |")
            done_tags += done
    return {
        "specs": len(specs),
        "states": states,
        "total_tags_in_progress": total_tags,
        "done_tags": done_tags,
    }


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
    p_run.add_argument("--mode", required=True, choices=["ANALYZE", "PLAN", "DESIGN", "EXECUTE", "DOCUMENT", "FOLLOWUP", "CLOSE"])
    p_run.add_argument("--tag", help="PL-### tag for EXECUTE mode")
    p_run.add_argument("--repo-root", default=".")

    args = parser.parse_args()
    repo_root = Path(args.repo_root).resolve()

    if args.command == "intake":
        print(f"# Intel Planning Intake: {args.name}")
        print(f"Goal: {args.goal}")
        print("")
        print("Next: intel-planning PLAN feature=<slug> name=\"<name>\"")
        return 0

    if args.command == "status":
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

    if args.command == "run-mode":
        print(f"Running mode {args.mode} on spec {args.spec}")
        print("(Delegate to spec-plan-docs scripts — see SKILL.md invocation examples)")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
