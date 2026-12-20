#!/usr/bin/env python3
"""Source-checkout Intel Planning orchestrator; execution modes remain manual."""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import spec_root  # noqa: E402


def spec_list(root: Path) -> list[Path]:
    """List existing feature spec directories."""
    path = spec_root(root)
    return sorted(p for p in path.iterdir() if p.is_dir() and p.name != "_learning-log") if path.is_dir() else []


def spec_state(spec: Path) -> str:
    """Read the state field from a spec metadata file."""
    try:
        return json.loads((spec / "meta.json").read_text(encoding="utf-8")).get("state", "unknown")
    except FileNotFoundError:
        return "unknown"
    except (OSError, json.JSONDecodeError):
        return "invalid"


def progress_summary(root: Path) -> dict:
    """Summarize task counts and declared spec states."""
    specs = spec_list(root)
    states: dict[str, int] = {}
    total = done = 0
    for spec in specs:
        state = spec_state(spec)
        states[state] = states.get(state, 0) + 1
        path = spec / "progress.md"
        if path.is_file():
            content = path.read_text(encoding="utf-8")
            total += len(re.findall(r"PL-\d{3}", content))
            done += len(re.findall(r"\|\s*PL-\d{3}\s*\|\s*done\s*\|", content))
    return {"specs": len(specs), "states": states, "total_tags_in_progress": total, "done_tags": done}


def run_script(name: str, argv: list[str]) -> int:
    """Run a sibling repository script and return its exit code."""
    path = Path(__file__).resolve().parent / name
    if not path.is_file():
        print(f"Required script missing: {path}", file=sys.stderr)
        return 2
    return subprocess.run([sys.executable, str(path), *argv], check=False).returncode


def resolve_spec(value: str, root: Path) -> Path | None:
    """Resolve an absolute or repository-relative feature spec directory."""
    path = Path(value)
    if not path.is_absolute():
        path = root / path
    if path.is_dir():
        return path.resolve()
    path = spec_root(root) / value
    return path.resolve() if path.is_dir() else None


def cmd_intake(args: argparse.Namespace) -> int:
    """Print a concise feature intake brief."""
    print(f"# Intel Planning Intake: {args.name}\nGoal: {args.goal}")
    print("Next: python scripts/intel-plan.py run-mode --spec <spec-dir> --mode PLAN")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    """Print a repository-wide spec status summary."""
    root = Path(args.repo_root).resolve()
    summary = progress_summary(root)
    print("# Intel Planning — Execution Status")
    print(f"Total specs: {summary['specs']} | States: {summary['states']}")
    print(f"PL tags: {summary['total_tags_in_progress']} | Done: {summary['done_tags']}")
    for spec in spec_list(root):
        print(f"  {spec.relative_to(root)} — {spec_state(spec)}")
    return 0


def cmd_run_mode(args: argparse.Namespace) -> int:
    """Dispatch deterministic modes and identify agent-guided modes."""
    root = Path(args.repo_root).resolve()
    spec = resolve_spec(args.spec, root)
    if spec is None:
        print(f"Spec directory not found: {args.spec}", file=sys.stderr)
        return 2
    mode = args.mode.upper()
    if mode == "ANALYZE":
        return run_script("discover.py", ["--repo-root", str(root)])
    if mode in {"PLAN", "REFINE"}:
        return run_script("lint_plan.py", [str(spec)])
    if mode == "DESIGN":
        return run_script("project_design.py", [str(spec)])
    if mode == "AUTO":
        print("Partial AUTO: ANALYZE -> PLAN -> DESIGN")
        for name, argv in [
            ("discover.py", ["--repo-root", str(root)]),
            ("lint_plan.py", [str(spec)]),
            ("project_design.py", [str(spec)]),
        ]:
            result = run_script(name, argv)
            if result:
                return result
        print("AUTO stops before EXECUTE, DOCUMENT, FOLLOWUP, and CLOSE; those remain manual.")
        return 0
    if mode == "EXECUTE":
        if not args.tag or not re.fullmatch(r"PL-\d{3}", args.tag):
            print("EXECUTE requires --tag PL-###.", file=sys.stderr)
            return 2
        print(f"Manual execution requested for {args.tag}; no source files are edited by this CLI.")
        return 0
    print(f"{mode} is agent-guided/manual for {spec}; no automated action was taken.")
    return 0


def main() -> int:
    """Parse CLI arguments and dispatch commands."""
    parser = argparse.ArgumentParser(description="Intel Planning source-checkout orchestrator")
    sub = parser.add_subparsers(dest="command", required=True)
    intake = sub.add_parser("intake")
    intake.add_argument("--name", required=True)
    intake.add_argument("--goal", required=True)
    status = sub.add_parser("status")
    status.add_argument("--repo-root", default=".")
    run = sub.add_parser("run-mode")
    run.add_argument("--spec", required=True)
    run.add_argument("--mode", required=True, choices=[
        "ANALYZE", "PLAN", "DESIGN", "EXECUTE", "DOCUMENT", "FOLLOWUP", "CLOSE", "REFINE", "AUTO"])
    run.add_argument("--tag")
    run.add_argument("--repo-root", default=".")
    args = parser.parse_args()
    if args.command == "intake":
        return cmd_intake(args)
    if args.command == "status":
        return cmd_status(args)
    return cmd_run_mode(args)


if __name__ == "__main__":
    sys.exit(main())
