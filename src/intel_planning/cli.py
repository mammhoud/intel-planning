"""Intel Planning Python CLI.

The wheel supports intake, init, and status. Repository-script modes require a
source checkout or INTEL_PLANNING_SCRIPTS pointing to the scripts directory.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

from .evidence import read_manifest, snapshot_files, verify_manifest, write_manifest
from .profiles import PLANNING_PROFILES, TASKING_PROFILES


def _find_skill_scripts() -> Path | None:
    """Find repository scripts in configured and conventional skill locations."""
    import os
    candidates = []
    configured = os.environ.get("INTEL_PLANNING_SCRIPTS")
    if configured:
        candidates.append(Path(configured).expanduser())
    candidates.extend([
        Path.home() / ".agents/skills/intel-planning/scripts",
        Path.cwd() / ".agents/skills/intel-planning/scripts",
        Path(__file__).resolve().parents[2] / "scripts",
    ])
    return next((p.resolve() for p in candidates if p.is_dir()), None)


def _run_script(script_name: str, args: list[str]) -> int:
    """Run a repository script, reporting a useful error when not installed."""
    import subprocess
    scripts = _find_skill_scripts()
    if scripts is None:
        print("This mode requires repository scripts. Use a source checkout or set "
              "INTEL_PLANNING_SCRIPTS to its scripts directory.", file=sys.stderr)
        return 2
    path = scripts / script_name
    if not path.is_file():
        print(f"Required script not found: {path}", file=sys.stderr)
        return 2
    return subprocess.run([sys.executable, str(path), *args], check=False).returncode


def cmd_intake(args: argparse.Namespace) -> int:
    """Print a concise feature intake brief."""
    print(f"# Intel Planning Intake: {args.name}\nGoal: {args.goal}")
    print('Next: intel-planning init <feature-slug> --name "<Feature Name>"')
    return 0


def _find_spec_template() -> Path | None:
    """Find an optional installed skill or source-checkout template directory."""
    import os
    candidates = []
    configured = os.environ.get("INTEL_PLANNING_TEMPLATE")
    if configured:
        candidates.append(Path(configured).expanduser())
    candidates.extend([
        Path.home() / ".agents/skills/intel-planning/spec-template",
        Path.cwd() / "spec-template",
        Path.cwd() / ".agents/skills/intel-planning/spec-template",
        Path(__file__).resolve().parents[2] / "spec-template",
    ])
    return next((p.resolve() for p in candidates if p.is_dir()), None)


PLACEHOLDERS = {
    "<feature-slug>": "slug", "<slug>": "slug", "<Feature Name>": "name",
    "<feature>": "slug", "<human-readable>": "name", "<profile>": "profile",
    "<ISO-8601 timestamp>": "timestamp", "<ISO-8601>": "timestamp", "<date>": "date",
}


def _render_template(content: str, values: dict[str, str]) -> str:
    """Replace documented placeholders in a spec template."""
    for placeholder, key in PLACEHOLDERS.items():
        content = content.replace(placeholder, values[key])
    return content


def cmd_init(args: argparse.Namespace) -> int:
    """Create a spec scaffold, using templates when available."""
    import datetime as dt
    import shutil
    root = Path(args.repo_root).resolve()
    slug = args.slug.strip()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        print(f"Invalid feature slug: {slug}", file=sys.stderr)
        return 2
    dest = root / "docs/plans/specs" / slug
    if dest.exists() and not args.force:
        print(f"Spec already exists: {dest}", file=sys.stderr)
        return 2
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    values = {"slug": slug, "name": args.name or slug.replace("-", " ").title(),
              "profile": args.profile, "timestamp": now, "date": now[:10]}
    template = _find_spec_template()
    if template:
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(template, dest)
        for path in dest.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".json"}:
                path.write_text(_render_template(path.read_text(encoding="utf-8"), values),
                                encoding="utf-8")
    else:
        dest.mkdir(parents=True, exist_ok=True)
        meta = {"feature": slug, "name": values["name"], "state": "draft",
                "profile": values["profile"], "engine": "skill-discovery", "skills": [],
                "tags": {"first": "PL-001", "last": "PL-001"},
                "gates": {f"G{i}": False for i in range(1, 11)},
                "history": [{"state": "draft", "at": now, "by": "agent",
                             "note": "initial intake"}], "created": now, "updated": now}
        (dest / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        (dest / "progress.md").write_text(
            "# Progress — " + slug + "\n\n"
            "| Tag | Status | Added | Not Added | Evidence | Last Verified |\n"
            "|-----|--------|-------|-----------|----------|---------------|\n"
            "| PL-001 | not-started | — | — | — | — |\n", encoding="utf-8")
    (dest / "prompts").mkdir(exist_ok=True)
    print(f"Created spec: {dest.relative_to(root)}")
    if not template:
        print("Repository templates unavailable; created a minimal portable scaffold.")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    """Render the progress dashboard."""
    from .dashboard import build
    output = build(args.repo_root, args.format)
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Wrote {args.output}")
    else:
        print(output, end="" if output.endswith("\n") else "\n")
    return 0


def _resolve_spec(spec: str, root: Path) -> Path | None:
    """Resolve a spec path from an absolute or repository-relative argument."""
    candidate = Path(spec)
    if not candidate.is_absolute():
        candidate = root / candidate
    if candidate.is_dir():
        return candidate.resolve()
    candidate = root / "docs/plans/specs" / spec
    return candidate.resolve() if candidate.is_dir() else None


def cmd_run_mode(args: argparse.Namespace) -> int:
    """Run deterministic modes and clearly identify agent-guided modes."""
    root = Path(args.repo_root).resolve()
    spec = _resolve_spec(args.spec, root)
    if spec is None:
        print(f"Spec directory not found: {args.spec}", file=sys.stderr)
        return 2
    mode = args.mode.upper()
    if mode == "ANALYZE":
        return _run_script("discover.py", ["--repo-root", str(root)])
    if mode in {"PLAN", "REFINE"}:
        return _run_script("lint_plan.py", [str(spec)])
    if mode == "DESIGN":
        return _run_script("project_design.py", [str(spec)])
    if mode == "AUTO":
        steps = [("discover.py", ["--repo-root", str(root)]),
                 ("lint_plan.py", [str(spec)]), ("project_design.py", [str(spec)])]
        for name, argv in steps:
            result = _run_script(name, argv)
            if result:
                return result
        print("Partial AUTO complete: discovery, lint, and design. "
              "Execution, documentation, follow-up, and closeout remain manual.")
        return 0
    if mode == "EXECUTE":
        if not args.tag or not re.fullmatch(r"PL-\d{3}", args.tag):
            print("EXECUTE requires --tag PL-###.", file=sys.stderr)
            return 2
        print(f"Manual execution requested for {args.tag}; this CLI does not edit source files.")
        return 0
    print(f"{mode} is agent-guided/manual; no automated action was taken.")
    return 0


def cmd_profiles(args: argparse.Namespace) -> int:
    """Print supported planning and task-execution profiles."""
    print("# Planning profiles")
    for item in PLANNING_PROFILES.values():
        print(f"- **{item.name}**: {item.purpose}. Use when: {item.use_when}")
        print(f"  Outputs: {', '.join(item.required_outputs)}")
    print("\\n# Tasking profiles")
    for item in TASKING_PROFILES.values():
        print(f"- **{item.name}**: {item.purpose}. Use when: {item.use_when}")
        print(f"  Coordination: {item.coordination}")
    return 0


def cmd_evidence(args: argparse.Namespace) -> int:
    """Create or verify SHA-256 fingerprints for selected source files."""
    root = Path(args.repo_root).resolve()
    if args.evidence_action == "snapshot":
        manifest = snapshot_files(
            root, args.paths, base_commit=args.base_commit, analysis_id=args.analysis_id
        )
        write_manifest(manifest, args.output)
        print(f"Wrote evidence manifest: {args.output}")
        print(f"Manifest SHA-256: {__import__('intel_planning.evidence', fromlist=['manifest_digest']).manifest_digest(manifest)}")
        return 0
    manifest = read_manifest(args.manifest)
    valid, findings = verify_manifest(root, manifest)
    for finding in findings:
        print(f"{'OK' if valid else 'CHECK'}: {finding}")
    return 0 if valid else 1


def main() -> None:
    """Parse CLI arguments and dispatch commands."""
    parser = argparse.ArgumentParser(
        description="Intel Planning — evidence-driven planning and verifiable delivery")
    sub = parser.add_subparsers(dest="command", required=True)
    intake = sub.add_parser("intake")
    intake.add_argument("--name", required=True)
    intake.add_argument("--goal", required=True)
    status = sub.add_parser("status")
    status.add_argument("--repo-root", default=".")
    status.add_argument("--format", default="md", choices=["md", "json", "html"])
    status.add_argument("--output")
    init = sub.add_parser("init")
    init.add_argument("slug")
    init.add_argument("--name")
    init.add_argument("--profile", default="standard", choices=["micro", "quick", "standard", "deep", "critical"])
    init.add_argument("--repo-root", default=".")
    init.add_argument("--force", action="store_true")
    run = sub.add_parser("run-mode")
    run.add_argument("--spec", required=True)
    run.add_argument("--mode", required=True, choices=[
        "ANALYZE", "PLAN", "DESIGN", "EXECUTE", "DOCUMENT", "FOLLOWUP",
        "CLOSE", "REFINE", "AUTO"])
    run.add_argument("--tag")
    run.add_argument("--repo-root", default=".")
    profiles = sub.add_parser("profiles", help="list planning and tasking profiles")
    evidence = sub.add_parser("evidence", help="create or verify source evidence hashes")
    evidence_sub = evidence.add_subparsers(dest="evidence_action", required=True)
    snapshot = evidence_sub.add_parser("snapshot", help="hash selected source files")
    snapshot.add_argument("--repo-root", default=".")
    snapshot.add_argument("--paths", nargs="+", required=True)
    snapshot.add_argument("--output", default=".intel-planning/evidence-manifest.json")
    snapshot.add_argument("--base-commit")
    snapshot.add_argument("--analysis-id")
    verify = evidence_sub.add_parser("verify", help="check files against a manifest")
    verify.add_argument("--repo-root", default=".")
    verify.add_argument("--manifest", required=True)
    args = parser.parse_args()
    if args.command == "profiles":
        sys.exit(cmd_profiles(args))
    if args.command == "evidence":
        sys.exit(cmd_evidence(args))
    if args.command == "intake":
        sys.exit(cmd_intake(args))
    if args.command == "init":
        sys.exit(cmd_init(args))
    if args.command == "status":
        sys.exit(cmd_status(args))
    if args.command == "run-mode":
        sys.exit(cmd_run_mode(args))


if __name__ == "__main__":
    main()
