"""Command-line entry point for the intel-planning Python package.

This module provides the `intel-planning` console script entry point defined
in pyproject.toml. It delegates to the orchestration scripts in the
skills/intel-planning/scripts/ directory when run from a skill checkout,
or provides a standalone Python API when installed as a package.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _find_skill_scripts() -> Path | None:
    """Locate the intel-planning skill scripts directory.

    Search order:
    1. Environment variable INTEL_PLANNING_SCRIPTS
    2. ~/.agents/skills/intel-planning/scripts
    3. Current working directory's .agents/skills/intel-planning/scripts
    4. The package's own scripts/ directory (if bundled)
    """
    import os

    env = os.environ.get("INTEL_PLANNING_SCRIPTS")
    if env:
        p = Path(env).expanduser().resolve()
        if p.is_dir():
            return p

    home = Path.home() / ".agents" / "skills" / "intel-planning" / "scripts"
    if home.is_dir():
        return home

    cwd = Path.cwd() / ".agents" / "skills" / "intel-planning" / "scripts"
    if cwd.is_dir():
        return cwd

    # Bundled with the package
    pkg = Path(__file__).resolve().parent.parent / "scripts"
    if pkg.is_dir():
        return pkg

    return None


def _run_script(script_name: str, args: list[str]) -> int:
    """Run a skill script with the given arguments."""
    import subprocess

    scripts_dir = _find_skill_scripts()
    if scripts_dir is None:
        print(
            "Error: intel-planning skill scripts not found. "
            "Set INTEL_PLANNING_SCRIPTS or install from a skill checkout.",
            file=sys.stderr,
        )
        return 1

    script_path = scripts_dir / script_name
    if not script_path.is_file():
        print(f"Error: script not found: {script_path}", file=sys.stderr)
        return 1

    result = subprocess.run([sys.executable, str(script_path)] + args)
    return result.returncode


def cmd_intake(args: argparse.Namespace) -> int:
    """Create a feature brief."""
    print(f"# Intel Planning Intake: {args.name}")
    print(f"Goal: {args.goal}")
    print("")
    print("Next: intel-planning plan --feature <slug> --name \"<name>\"")
    return 0


def _find_spec_template() -> Path | None:
    """Locate the bundled spec-template directory."""
    import os

    candidates = []
    env = os.environ.get("INTEL_PLANNING_TEMPLATE")
    if env:
        candidates.append(Path(env).expanduser())
    candidates.append(Path.home() / ".agents" / "skills" / "intel-planning" / "spec-template")
    candidates.append(Path.cwd() / "spec-template")
    candidates.append(Path.cwd() / ".agents" / "skills" / "intel-planning" / "spec-template")
    candidates.append(Path(__file__).resolve().parent.parent.parent / "spec-template")

    for c in candidates:
        if c.is_dir():
            return c
    return None


PLACEHOLDERS = {
    "<feature-slug>": "slug",
    "<slug>": "slug",
    "<Feature Name>": "name",
    "<feature>": "slug",
    "<human-readable>": "name",
    "<profile>": "profile",
    "<ISO-8601 timestamp>": "timestamp",
    "<ISO-8601>": "timestamp",
    "<date>": "date",
}


def _render_template(text: str, values: dict[str, str]) -> str:
    for placeholder, key in PLACEHOLDERS.items():
        text = text.replace(placeholder, values[key])
    return text


def cmd_init(args: argparse.Namespace) -> int:
    """Scaffold a new spec directory from spec-template."""
    import datetime as _dt
    import shutil

    repo_root = Path(args.repo_root).resolve()
    slug = args.slug.strip()
    if not slug or "/" in slug or slug.startswith("."):
        print(f"Error: invalid slug '{slug}'", file=sys.stderr)
        return 1

    dest = repo_root / "docs" / "plans" / "specs" / slug
    if dest.exists() and not args.force:
        print(f"Error: spec already exists: {dest} (use --force to overwrite)", file=sys.stderr)
        return 1

    now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()
    values = {
        "slug": slug,
        "name": args.name or slug.replace("-", " ").title(),
        "profile": args.profile,
        "timestamp": now,
        "date": now[:10],
    }

    template = _find_spec_template()
    if template:
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(template, dest)
        for path in dest.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".json"}:
                path.write_text(_render_template(path.read_text(), values))
    else:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "meta.json").write_text(
            json.dumps(
                {
                    "feature": slug,
                    "name": values["name"],
                    "state": "draft",
                    "profile": values["profile"],
                    "engine": "skill-discovery",
                    "skills": [],
                    "tags": {"first": "PL-001", "last": "PL-001"},
                    "gates": {f"G{i}": False for i in range(1, 11)},
                    "history": [{"state": "draft", "at": now, "by": "agent", "note": "initial intake"}],
                    "created": now,
                    "updated": now,
                },
                indent=2,
            )
            + "\n"
        )
        (dest / "progress.md").write_text(
            "# Progress — " + slug + "\n\n"
            "| Tag | Status | Added | Not Added | Evidence | Last Verified |\n"
            "|-----|--------|-------|-----------|----------|---------------|\n"
            "| PL-001 | not-started | — | — | — | — |\n"
        )

    (dest / "prompts").mkdir(exist_ok=True)

    print(f"Created spec: {dest.relative_to(repo_root)}")
    print("")
    print("Next steps:")
    print(f"  1. Fill usecase.md and analysis.md")
    print(f"  2. python scripts/discover.py --repo-root {repo_root}")
    print(f"  3. python scripts/tags.py next -n 12 --spec {dest}")
    print(f"  4. python scripts/lint_plan.py {dest}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    """Show execution status across all specs."""
    from .dashboard import build

    output = build(args.repo_root, args.format)
    if args.output:
        Path(args.output).write_text(output)
        print(f"Wrote {args.output}")
    else:
        print(output, end="" if output.endswith("\n") else "\n")
    return 0


def cmd_run_mode(args: argparse.Namespace) -> int:
    """Run a spec-plan-docs mode on a spec."""
    mode = args.mode.upper()
    spec = args.spec

    mode_script_map = {
        "ANALYZE": "discover.py",
        "PLAN": "lint_plan.py",
        "DESIGN": "project_design.py",
        "EXECUTE": None,  # Execute is manual per-tag
        "DOCUMENT": None,  # Document is manual
        "FOLLOWUP": None,  # Followup is manual
        "CLOSE": None,  # Close is manual
    }

    script = mode_script_map.get(mode)
    if script:
        return _run_script(script, [spec])

    if mode == "EXECUTE":
        if not args.tag:
            print("Error: --tag is required for EXECUTE mode", file=sys.stderr)
            return 1
        print(f"Execute tag {args.tag} on spec {spec}")
        print("Update progress.md with Added/Not Added for the tag")
        return 0

    print(f"Mode {mode} is manual — see SKILL.md invocation examples")
    return 0


def main() -> None:
    """Main entry point for the intel-planning console script."""
    parser = argparse.ArgumentParser(
        description="Intel Planning — Strategic Planning & Execution Intelligence"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_intake = sub.add_parser("intake", help="Create a feature brief")
    p_intake.add_argument("--name", required=True)
    p_intake.add_argument("--goal", required=True)
    p_intake.add_argument("--repo-root", default=".")

    p_status = sub.add_parser("status", help="Show execution status across all specs")
    p_status.add_argument("--repo-root", default=".")
    p_status.add_argument(
        "--format", default="md", choices=["md", "json", "html"], help="Dashboard format"
    )
    p_status.add_argument("--output", help="Write the dashboard to a file")

    p_init = sub.add_parser("init", help="Scaffold a new spec directory")
    p_init.add_argument("slug", help="Feature slug, e.g. docs-reorganization")
    p_init.add_argument("--name", help="Human-readable feature name")
    p_init.add_argument("--profile", default="standard")
    p_init.add_argument("--repo-root", default=".")
    p_init.add_argument("--force", action="store_true", help="Overwrite an existing spec")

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

    if args.command == "intake":
        sys.exit(cmd_intake(args))
    elif args.command == "init":
        sys.exit(cmd_init(args))
    elif args.command == "status":
        sys.exit(cmd_status(args))
    elif args.command == "run-mode":
        sys.exit(cmd_run_mode(args))


if __name__ == "__main__":
    main()
