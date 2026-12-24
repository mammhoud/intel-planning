"""Intel Planning Python CLI.

Evidence hashing and profile commands are package-native. The wheel supports
intake, init, status, and update. Repository-script modes require a source
checkout or INTEL_PLANNING_SCRIPTS pointing to the scripts directory.
"""
from __future__ import annotations
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from .evidence import manifest_digest, read_manifest, snapshot_files, verify_manifest, write_manifest
from .profiles import PLANNING_PROFILES, TASKING_PROFILES
from .result_tuning import TUNING_PROFILES, tune_markdown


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



def cmd_adaptive(args: argparse.Namespace) -> int:
    """Inspect or verify the adaptive learning ledger without executing actions."""
    from .adaptive import AdaptivePlanningController

    try:
        controller = AdaptivePlanningController(args.ledger)
        integrity = controller.ledger.verify()
        if args.adaptive_action == "verify":
            print(json.dumps(integrity, indent=2))
            return 0
        report = {
            "integrity": integrity,
            "metrics": controller.metrics(),
            "patterns": controller.detect_patterns(),
            "learned_events": len(controller.learner.events),
        }
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(f"Adaptive ledger validation failed: {exc}", file=sys.stderr)
        return 2


def cmd_report(args: argparse.Namespace) -> int:
    """Generate a single-file visual analysis report."""
    from .dashboard import collect
    from .visual_report import build_report

    root = Path(args.repo_root).resolve()
    if args.input:
        try:
            payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"Could not read report input: {exc}", file=sys.stderr)
            return 2
        if not isinstance(payload, dict):
            print("Report input must be a JSON object.", file=sys.stderr)
            return 2
    else:
        payload = {
            "project": {"name": root.name or "Intel Planning", "repository_root": str(root)},
            "summary": {"description": "Portfolio dashboard generated from discovered spec folders."},
            "specs": collect(root),
        }
    ledger_path = root / ".intel-planning" / "adaptive-learning.jsonl"
    if "adaptive" not in payload and ledger_path.is_file():
        from .adaptive import AdaptivePlanningController
        try:
            controller = AdaptivePlanningController(ledger_path)
            payload["adaptive"] = {
                "integrity": controller.ledger.verify(),
                "metrics": controller.metrics(),
                "patterns": controller.detect_patterns(),
            }
        except (OSError, ValueError, TypeError) as exc:
            payload["adaptive"] = {
                "integrity": {"valid": False, "error": str(exc), "path": str(ledger_path)},
                "metrics": {},
                "patterns": [],
            }
    try:
        destination = build_report(
            payload, args.output, title=args.title, template_path=args.template,
            use_cdn=not args.no_cdn,
        )
    except (OSError, ValueError, TypeError) as exc:
        print(f"Could not generate visual report: {exc}", file=sys.stderr)
        return 2
    print(f"Generated visual report: {destination.resolve()}")
    return 0


def cmd_profiles(args: argparse.Namespace) -> int:
    """Print supported planning and task-execution profiles."""
    print("# Planning profiles")
    for item in PLANNING_PROFILES.values():
        print(f"- **{item.name}**: {item.purpose}. Use when: {item.use_when}")
        print(f"  Outputs: {', '.join(item.required_outputs)}")
    print("\n# Tasking profiles")
    for item in TASKING_PROFILES.values():
        print(f"- **{item.name}**: {item.purpose}. Use when: {item.use_when}")
        print(f"  Coordination: {item.coordination}")
    return 0


def cmd_tune(args: argparse.Namespace) -> int:
    """Tune a generated Markdown artifact and emit a quality report."""
    source = Path(args.input)
    content = source.read_text(encoding="utf-8")
    report = tune_markdown(
        content, profile=args.profile, required_headings=args.require_heading
    )
    destination = Path(args.output) if args.output else source.with_name(f"{source.stem}.tuned{source.suffix}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(report.tuned, encoding="utf-8")
    payload = report.to_dict()
    print(json.dumps(payload, indent=2))
    if args.report:
        Path(args.report).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return 0 if report.passed else 1


def cmd_evidence(args: argparse.Namespace) -> int:
    """Create or verify SHA-256 fingerprints for selected source files."""
    root = Path(args.repo_root).resolve()
    if args.evidence_action == "snapshot":
        manifest = snapshot_files(
            root, args.paths, base_commit=args.base_commit, analysis_id=args.analysis_id
        )
        write_manifest(manifest, args.output)
        print(f"Wrote evidence manifest: {args.output}")
        print(f"Manifest SHA-256: {manifest_digest(manifest)}")
        return 0
    manifest = read_manifest(args.manifest)
    valid, findings = verify_manifest(root, manifest)
    for finding in findings:
        print(f"{'OK' if valid else 'CHECK'}: {finding}")
    return 0 if valid else 1


def cmd_update(args: argparse.Namespace) -> int:
    """Update the installed skill to the latest from GitHub.

    Resolves the skill source directory (``--skill-dir`` or
    ``INTEL_PLANNING_SKILL_DIR`` env or the editable install location), fetches
    from the configured remote (``--repo`` / ``origin``), fast-forwards the
    local branch onto the remote branch when local is behind and non-divergent,
    then re-installs the package in place so the ``intel-planning`` console
    script reflects the latest code.
    """
    skill_dir = Path(args.skill_dir or os.environ.get("INTEL_PLANNING_SKILL_DIR", "")).expanduser()
    remote = args.repo or "origin"
    if not skill_dir or not skill_dir.is_dir():
        # Resolve the editable install location from the imported package.
        import intel_planning
        skill_dir = Path(intel_planning.__file__).resolve().parents[1]
        # intel_planning/__init__.py -> <skill>/src/intel_planning/ -> parents[1] = src
        # parents[2] = skill root
        skill_dir = skill_dir.parent

    git = shutil.which("git")
    if git is None:
        print("git is required to update from GitHub.", file=sys.stderr)
        return 2

    def run(argv: list[str], **kwargs) -> subprocess.CompletedProcess:
        return subprocess.run(argv, cwd=str(skill_dir), text=True,
                              capture_output=True, **kwargs)

    # Sanity: must be a git repository with the configured remote.
    if not (skill_dir / ".git").is_dir():
        print(f"Not a git repository: {skill_dir}", file=sys.stderr)
        return 2
    remotes = run(["git", "remote"]).stdout.split()
    if remote not in remotes:
        print(f"No '{remote}' remote configured.", file=sys.stderr)
        return 2

    # Fetch the latest from the remote.
    fetch = run(["git", "fetch", remote, "--prune"])
    if fetch.returncode != 0:
        print(f"git fetch {remote} failed:", fetch.stderr.strip(), file=sys.stderr)
        return 2

    local_head = run(["git", "rev-parse", "HEAD"]).stdout.strip()
    remote_head = run(["git", "rev-parse", f"{remote}/main"]).stdout.strip()
    merge_base = run(["git", "merge-base", "HEAD", f"{remote}/main"]).stdout.strip()

    if local_head == remote_head:
        print(f"Already up to date ({local_head[:12]}).")
        return 0

    if merge_base == local_head:
        # Local main is strictly behind remote/main: fast-forward.
        ff = run(["git", "merge", "--ff-only", f"{remote}/main"])
        if ff.returncode != 0:
            print("Fast-forward merge failed:", ff.stderr.strip(), file=sys.stderr)
            return 2
        new_head = run(["git", "rev-parse", "HEAD"]).stdout.strip()
        print(f"Updated to {new_head[:12]} (was {local_head[:12]}).")
    elif merge_base == remote_head:
        print("Local main has commits not on remote/main; refusing to overwrite.",
              file=sys.stderr)
        return 2
    else:
        print("Local main and remote/main have diverged; refusing to overwrite.",
              file=sys.stderr)
        return 2

    # Re-install the package so the console script picks up the latest code.
    reinstall = run([sys.executable, "-m", "pip", "install", "-e", ".", "--quiet"])
    if reinstall.returncode != 0:
        print("pip reinstall failed:", reinstall.stderr.strip(), file=sys.stderr)
        return 2

    import intel_planning as ip
    print(f"Reinstalled intel-planning {ip.__version__}.")
    return 0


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
    report = sub.add_parser("report", help="generate a single-file visual analysis dashboard")
    report.add_argument("--input", help="analysis payload JSON; omit for spec portfolio discovery")
    report.add_argument("--repo-root", default=".")
    report.add_argument("--output", default="intel-planning-report.html")
    report.add_argument("--title")
    report.add_argument("--template", help="custom HTML template")
    report.add_argument("--no-cdn", action="store_true", help="disable optional CDN assets")
    adaptive = sub.add_parser("adaptive", help="inspect and verify reviewed adaptive-learning history")
    adaptive_sub = adaptive.add_subparsers(dest="adaptive_action", required=True)
    adaptive_status = adaptive_sub.add_parser("status", help="show selection accuracy, rework, and patterns")
    adaptive_status.add_argument("--ledger", default=".intel-planning/adaptive-learning.jsonl")
    adaptive_verify = adaptive_sub.add_parser("verify", help="verify the learning ledger hash chain")
    adaptive_verify.add_argument("--ledger", default=".intel-planning/adaptive-learning.jsonl")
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
    sub.add_parser("profiles", help="list planning and tasking profiles")
    tune = sub.add_parser("tune", help="refine and quality-check a generated Markdown result")
    tune.add_argument("input", help="Markdown artifact to tune")
    tune.add_argument("--output", help="output path; defaults to in-place update")
    tune.add_argument("--profile", choices=sorted(TUNING_PROFILES), default="standard")
    tune.add_argument("--require-heading", action="append", default=[])
    tune.add_argument("--report", help="optional JSON quality report path")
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
    update = sub.add_parser("update", help="update the installed skill to latest from GitHub")
    update.add_argument("--skill-dir", help="skill source directory; defaults to the editable install location")
    update.add_argument("--repo", default="origin", help="remote to fetch from")
    args = parser.parse_args()
    if args.command == "profiles":
        sys.exit(cmd_profiles(args))
    if args.command == "tune":
        sys.exit(cmd_tune(args))
    if args.command == "evidence":
        sys.exit(cmd_evidence(args))
    if args.command == "intake":
        sys.exit(cmd_intake(args))
    if args.command == "init":
        sys.exit(cmd_init(args))
    if args.command == "status":
        sys.exit(cmd_status(args))
    if args.command == "adaptive":
        sys.exit(cmd_adaptive(args))
    if args.command == "report":
        sys.exit(cmd_report(args))
    if args.command == "run-mode":
        sys.exit(cmd_run_mode(args))
    if args.command == "update":
        sys.exit(cmd_update(args))


if __name__ == "__main__":
    main()
