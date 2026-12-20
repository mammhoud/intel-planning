#!/usr/bin/env python3
"""lint_plan.py — Lint a spec plan directory for self-containedness and tag correctness.

Checks:
- meta.json exists and has valid state
- usecase.md, analysis.md, plan.md exist
- All PL-### tags in plan.md are defined exactly once (task header + Tags: field)
- PL-000 is not used as a task tag
- Every task has required fields: Feature, Phase, Tags, Depends on, Paths, Scope,
  Change, Sample, Verify, Remarks
- Paths referenced in tasks exist or are marked (new)
- No duplicate or orphan tags
- Every leaf task has a follow-up decision
- progress.md exists and has rows for all PL-### tags
- skills-used.md references only active/disabled/recommended states

Usage:
  python3 lint_plan.py <spec-dir>
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import spec_root  # noqa: E402

TAG_RE = re.compile(r"\bPL-(\d{3})\b")
REQUIRED_TASK_FIELDS = [
    "Feature", "Phase", "Tags", "Depends on", "Paths", "Scope",
    "Change", "Sample", "Verify", "Remarks",
]

ERRORS: list[str] = []
WARNINGS: list[str] = []


def error(msg: str) -> None:
    ERRORS.append(msg)


def warning(msg: str) -> None:
    WARNINGS.append(msg)


def load_json(path: Path) -> dict | None:
    if not path.is_file():
        error(f"missing required file: {path}")
        return None
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as e:
        error(f"invalid JSON in {path}: {e}")
        return None


def find_tags_in_text(text: str) -> set[int]:
    return {int(m.group(1)) for m in TAG_RE.finditer(text)}


def parse_tasks(plan_md: Path) -> list[dict]:
    """Parse plan.md into a list of task dicts with their PL-### tag."""
    if not plan_md.is_file():
        error(f"missing required file: {plan_md}")
        return []
    text = plan_md.read_text()
    tasks: list[dict] = []
    # Split on PL-### headers: lines starting with `## PL-###` or `### PL-###`
    blocks = re.split(r"(?m)^(#{2,3})\s+(PL-\d{3})\b", text)
    # blocks[0] is preamble, then pairs of (marker, tag, content)
    for i in range(1, len(blocks), 3):
        if i + 2 >= len(blocks):
            break
        tag = blocks[i + 1]
        content = blocks[i + 2]
        n = int(tag[3:])
        tasks.append({"tag": tag, "num": n, "content": content, "raw": text})
    return tasks


def check_meta(spec_dir: Path) -> dict | None:
    meta = load_json(spec_dir / "meta.json")
    if meta is None:
        return None
    state = meta.get("state", "unknown")
    valid_states = {"draft", "designed", "approved", "in-progress", "verified",
                    "documented", "done", "blocked", "superseded"}
    if state not in valid_states:
        error(f"meta.json state '{state}' is not valid (expected one of {sorted(valid_states)})")
    # Check history is a list
    history = meta.get("history", [])
    if not isinstance(history, list):
        error("meta.json 'history' should be a list")
    return meta


def check_required_files(spec_dir: Path) -> None:
    for fname in ["usecase.md", "analysis.md", "plan.md"]:
        if not (spec_dir / fname).is_file():
            error(f"missing required file: {fname}")


def check_plan_tasks(spec_dir: Path) -> tuple[dict[int, str], list[dict]]:
    """Return (tag_map, tasks). tag_map maps tag number -> tag string."""
    plan_md = spec_dir / "plan.md"
    tasks = parse_tasks(plan_md)
    tag_map: dict[int, str] = {}
    defined_tags: set[int] = set()
    duplicate_tags: set[int] = set()

    for task in tasks:
        n = task["num"]
        tag = task["tag"]
        if n == 0:
            error(f"PL-000 is reserved for plan-level remarks; cannot be a task tag ({tag})")
        if n in defined_tags:
            duplicate_tags.add(n)
        else:
            defined_tags.add(n)
            tag_map[n] = tag

        content = task["content"]
        # Check required fields
        for field in REQUIRED_TASK_FIELDS:
            if not re.search(rf"(?m)^{re.escape(field)}\s*:", content):
                warning(f"{tag}: missing or empty field '{field}'")

        # Check Tags: field contains this tag
        tags_match = re.search(r"(?m)^Tags\s*:(.+)$", content)
        if tags_match:
            tags_val = tags_match.group(1).strip()
            if tag not in tags_val:
                error(f"{tag}: Tags: field does not contain its own tag ({tags_val})")
        else:
            error(f"{tag}: missing Tags: field")

        # Paths: check each path mentioned
        paths_match = re.search(r"(?m)^Paths\s*:(.+)$", content)
        if paths_match:
            paths_val = paths_match.group(1).strip()
            # Split by comma or bullet
            for raw_path in re.split(r"[,•\n]", paths_val):
                p = raw_path.strip().strip("-`* ")
                if not p or p == "—" or p == "(new)":
                    continue
                # Strip leading / and check relative to repo root or spec dir
                p_clean = p.lstrip("/")
                # Check existence: under repo root (spec_dir parent chain)
                repo_root = spec_dir
                while repo_root.parent != repo_root and not (repo_root / ".git").is_dir():
                    repo_root = repo_root.parent
                full = repo_root / p_clean
                if not full.exists() and "(new)" not in content:
                    warning(f"{tag}: path not found in tree: {p_clean}")

    if duplicate_tags:
        for n in sorted(duplicate_tags):
            error(f"duplicate PL-### tag definition: PL-{n:03d}")

    # Check PL-000 not used as task tag
    if 0 in defined_tags:
        error("PL-000 used as a task tag (reserved)")

    return tag_map, tasks


def check_task_deprecations(tasks: list[dict]) -> None:
    """Validate deprecation dates, lifecycle tags, and replacement task links."""
    known_tags = {task["tag"] for task in tasks}
    today = date.today()
    for task in tasks:
        content = task["content"]
        lifecycle_match = re.search(r"(?mi)^[ \t]*(?:Lifecycle|lifecycle)\s*:\s*(active|deprecated|sunset|removed|superseded|blocked)\s*$", content)
        if not lifecycle_match:
            continue
        lifecycle = lifecycle_match.group(1).lower()
        tags_match = re.search(r"(?mi)^[ \t]*(?:Tags|tags)\s*:\s*(.+)$", content)
        tags = tags_match.group(1).lower() if tags_match else ""
        if lifecycle in {"deprecated", "sunset", "removed", "superseded"} and lifecycle not in tags:
            error(f"{task['tag']}: Lifecycle '{lifecycle}' must also appear in Tags:")
        keys = {
            "Announced at": ("Announced at", "announced_at"),
            "Effective from": ("Effective from", "effective_from"),
            "Removal on": ("Removal on", "removal_on"),
            "Last verified at": ("Last verified at", "last_verified_at"),
            "Deprecation source": ("Deprecation source", "source"),
            "Replacement": ("Replacement", "replacement"),
            "Deprecation reason": ("Deprecation reason", "reason"),
            "Removal evidence": ("Removal evidence", "removal_evidence"),
        }
        fields = {}
        for key, aliases in keys.items():
            for alias in aliases:
                match = re.search(rf"(?mi)^[ \t]*{re.escape(alias)}\s*:\s*(.+)$", content)
                if match:
                    value = match.group(1).strip().strip(chr(34) + chr(39))
                    fields[key] = "" if value.lower() in {"null", "none", "n/a", "-"} else value
                    break
        for key in ("Announced at", "Effective from", "Removal on", "Last verified at", "Deprecation source", "Deprecation reason"):
            if not fields.get(key):
                error(f"{task['tag']}: Lifecycle '{lifecycle}' requires '{key}'")
        if not fields.get("Replacement") and not fields.get("Removal evidence"):
            error(f"{task['tag']}: deprecation requires Replacement or Removal evidence")
        parsed = {}
        for key in ("Announced at", "Effective from", "Removal on", "Last verified at"):
            value = fields.get(key, "")
            if not value or value.lower() == "unknown":
                warning(f"{task['tag']}: {key} is unknown; verify from the source before approval")
                continue
            try:
                if "T" in value:
                    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
                    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                        error(f"{task['tag']}: {key} timestamp must include a timezone")
                    parsed[key] = timestamp.date()
                else:
                    parsed[key] = date.fromisoformat(value)
            except ValueError:
                error(f"{task['tag']}: {key} must be an ISO-8601 date or timestamp, got '{value}'")
        announced, effective = parsed.get("Announced at"), parsed.get("Effective from")
        removal, verified = parsed.get("Removal on"), parsed.get("Last verified at")
        if announced and effective and effective < announced:
            error(f"{task['tag']}: Effective from precedes Announced at")
        if effective and removal and removal < effective:
            error(f"{task['tag']}: Removal on precedes Effective from")
        if verified and verified > today:
            error(f"{task['tag']}: Last verified at is in the future")
        if verified and announced and verified < announced:
            warning(f"{task['tag']}: Last verified at predates the announcement")
        replacement = fields.get("Replacement", "")
        if replacement and replacement not in known_tags:
            error(f"{task['tag']}: replacement task '{replacement}' is not defined in plan.md")
        if lifecycle == "removed" and not fields.get("Removal evidence"):
            error(f"{task['tag']}: Lifecycle 'removed' requires Removal evidence")
        if replacement == task["tag"]:
            error(f"{task['tag']}: replacement cannot point to itself")

def check_orphan_tags(spec_dir: Path, tag_map: dict[int, str], state: str = "draft") -> None:
    """Find PL-### tags referenced in docs but not defined as tasks.

    Tags that only appear in followups.md are follow-up identifiers rather than
    task tags, so they are reported as warnings instead of errors. A spec still
    in ``draft`` is allowed to reference tags it has not defined yet.
    """
    all_refs: set[int] = set()
    followup_refs: set[int] = set()
    for p in spec_dir.rglob("*.md"):
        if p.name == "plan.md":
            continue
        refs = find_tags_in_text(p.read_text(errors="ignore"))
        all_refs |= refs
        if p.name == "followups.md":
            followup_refs |= refs

    defined = set(tag_map.keys())
    orphans = all_refs - defined - {0}  # PL-000 is plan-level, OK to reference
    for n in sorted(orphans):
        if n in followup_refs or state == "draft":
            warning(f"follow-up tag not defined as a task: PL-{n:03d}")
        else:
            error(f"orphan tag referenced but not defined as a task: PL-{n:03d}")


def check_leaf_tasks(spec_dir: Path, tasks: list[dict]) -> None:
    """Leaf tasks = tasks no other task depends on (excluding P0 research and P4 close phases)."""
    # Build dependency map
    deps: dict[int, set[int]] = {}
    for task in tasks:
        content = task["content"]
        dep_match = re.search(r"(?m)^Depends on\s*:(.+)$", content)
        dep_set: set[int] = set()
        if dep_match:
            dep_set = find_tags_in_text(dep_match.group(1))
        deps[task["num"]] = dep_set

    # A task is a leaf if no other task depends on it
    depended_upon: set[int] = set()
    for d in deps.values():
        depended_upon |= d

    for task in tasks:
        n = task["num"]
        if n in depended_upon:
            continue  # not a leaf
        # Check if it's in P0 (research) or P4 (close) — those are exempt
        phase_match = re.search(r"(?m)^Phase\s*:(.+)$", task["content"])
        phase = phase_match.group(1).strip() if phase_match else ""
        if phase in ("P0", "P4"):
            continue
        # Leaf task: must have a follow-up decision in Remarks or Comments
        remarks = re.search(r"(?m)^Remarks\s*:(.+)$", task["content"])
        comments = re.search(r"(?m)^Comments\s*:(.+)$", task["content"])
        followup = re.search(r"(?m)^Follow-up\s*:(.+)$", task["content"])
        has_followup = bool(remarks or comments or followup)
        if not has_followup:
            warning(f"PL-{n:03d}: leaf task with no follow-up decision (Remarks/Comments/Follow-up)")


PROGRESS_COLUMNS = ["Tag", "Status", "Added", "Not Added", "Evidence", "Last Verified"]
VALID_PROGRESS_STATUS = {
    "not-started", "in-progress", "added", "partial", "blocked", "done", "skipped",
}


def _parse_table_rows(text: str) -> tuple[list[str], list[dict[str, str]]]:
    """Parse the first markdown table in text into (headers, rows)."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 2:
        return [], []
    headers = [c.strip() for c in lines[0].strip("|").split("|")]
    rows: list[dict[str, str]] = []
    for line in lines[2:]:  # skip header + separator
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != len(headers):
            continue
        rows.append(dict(zip(headers, cells)))
    return headers, rows


def check_progress(spec_dir: Path, tag_map: dict[int, str]) -> None:
    progress = spec_dir / "progress.md"
    if not progress.is_file():
        error("missing progress.md (required for progress tracking)")
        return
    text = progress.read_text()
    # Validate the required table layout
    headers, rows = _parse_table_rows(text)
    if not headers:
        error("progress.md: no table found (expected a | Tag | Status | Added | Not Added | Evidence | Last Verified | table)")
        return
    missing_cols = [c for c in PROGRESS_COLUMNS if c not in headers]
    if missing_cols:
        error(f"progress.md: table missing columns: {', '.join(missing_cols)}")

    tags_in_table: set[str] = set()
    for row in rows:
        tag = row.get("Tag", "").strip("`").strip()
        if not TAG_RE.fullmatch(tag):
            warning(f"progress.md: invalid tag cell '{tag}'")
            continue
        tags_in_table.add(tag)
        status = row.get("Status", "").strip().lower()
        if status not in VALID_PROGRESS_STATUS:
            error(f"progress.md: {tag}: invalid status '{status}' (expected one of {sorted(VALID_PROGRESS_STATUS)})")
        if not row.get("Added", "").strip():
            warning(f"progress.md: {tag}: empty Added cell")
        if not row.get("Not Added", "").strip():
            warning(f"progress.md: {tag}: empty Not Added cell")

    # Check each PL-### tag has a row in progress.md
    for n in sorted(tag_map.keys()):
        tag = f"PL-{n:03d}"
        if tag not in tags_in_table:
            warning(f"progress.md: missing row for {tag}")


def check_skills_used(spec_dir: Path) -> None:
    skills = spec_dir / "skills-used.md"
    if not skills.is_file():
        warning("skills-used.md missing (recommended but not required)")
        return
    text = skills.read_text()
    # Should mention active/disabled/recommended states
    if "active" not in text.lower() and "disabled" not in text.lower():
        warning("skills-used.md: does not reference skill activation states")


def main(argv: list[str] | None = None) -> int:
    ERRORS.clear()
    WARNINGS.clear()
    parser = argparse.ArgumentParser(description="Lint a spec plan directory")
    parser.add_argument("spec_dir", help="Path to the spec directory")
    args = parser.parse_args(argv)

    spec_dir = Path(args.spec_dir).resolve()
    if not spec_dir.is_dir():
        # Try under docs/plans/specs/
        alt = spec_root(Path.cwd()) / args.spec_dir
        if alt.is_dir():
            spec_dir = alt
        else:
            print(f"Error: spec directory not found: {spec_dir}")
            return 1

    print(f"# Linting spec: {spec_dir}")
    print()

    meta = check_meta(spec_dir)
    state = (meta or {}).get("state", "draft")
    check_required_files(spec_dir)
    tag_map, tasks = check_plan_tasks(spec_dir)
    check_orphan_tags(spec_dir, tag_map, state)
    check_task_deprecations(tasks)
    check_leaf_tasks(spec_dir, tasks)
    check_progress(spec_dir, tag_map)
    check_skills_used(spec_dir)

    # Summary
    print(f"Errors: {len(ERRORS)}")
    for e in ERRORS:
        print(f"  [ERROR] {e}")
    print(f"Warnings: {len(WARNINGS)}")
    for w in WARNINGS:
        print(f"  [WARN]  {w}")
    print()
    if ERRORS:
        print("LINT FAILED — fix errors before approval.")
        return 1
    if WARNINGS:
        print("LINT PASSED with warnings — review before approval.")
        return 0
    print("LINT PASSED — plan is self-contained and ready for approval.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
