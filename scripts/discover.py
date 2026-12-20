#!/usr/bin/env python3
"""discover.py — Discover project structure for spec-plan-docs.

Read-only. Reports:
- Docs root and spec root
- All AGENTS.md / CLAUDE.md files
- Installed skills
- Git status summary
- Existing specs and their states
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import (  # noqa: E402
    find_docs_root, spec_root, load_config, find_agents_md,
    find_skills_installed, git_status, git_log, SKILL_DIR,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Discover project structure for spec-plan-docs")
    parser.add_argument("--repo-root", default=".", help="Repository root (default: cwd)")
    parser.add_argument("--area", help="Area filter for doc placement hints")
    parser.add_argument("--tags", help="Comma-separated PL-### tags to include")
    parser.add_argument("--edition", help="Edition filter")
    parser.add_argument("--verify-commands", action="store_true",
                        help="Show test/build commands for affected products")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    docs_root = find_docs_root(repo_root)
    cfg = load_config(repo_root)

    print(f"# Discovery Report — {repo_root.name}")
    print(f"Generated: repo root = {repo_root}")
    print()

    # Config
    print("## Config (.spec-plan.json)")
    if cfg:
        print(json.dumps(cfg, indent=2))
    else:
        print("(none — using defaults)")
    print()

    # Docs root
    print("## Docs Root")
    print(f"docs_root = {docs_root}")
    print(f"exists = {docs_root.is_dir()}")
    print()

    # Spec root
    spec_r = spec_root(repo_root)
    print(f"spec_root = {spec_r}")
    print(f"exists = {spec_r.is_dir()}")
    print()

    # AGENTS.md files
    print("## AGENTS.md / CLAUDE.md Files")
    agents = find_agents_md(repo_root)
    for p in agents:
        rel = p.relative_to(repo_root)
        print(f"- {rel}")
    print(f"Total: {len(agents)}")
    print()

    # Installed skills
    print("## Installed Skills (~/.agents/skills/)")
    skills = find_skills_installed()
    for s in skills:
        print(f"- {s.name}")
    print(f"Total: {len(skills)}")
    print()

    # Git status
    print("## Git Status")
    status = git_status(repo_root)
    if status:
        for line in status.splitlines()[:30]:
            print(f"  {line}")
        if len(status.splitlines()) > 30:
            print(f"  ... ({len(status.splitlines()) - 30} more lines)")
    else:
        print("(clean or not a git repo)")
    print()

    # Recent git log
    print("## Recent Git Log")
    log = git_log(repo_root)
    if log:
        for line in log.splitlines():
            print(f"  {line}")
    else:
        print("(no commits)")
    print()

    # Existing specs
    print("## Existing Specs")
    if spec_r.is_dir():
        specs = sorted([d for d in spec_r.iterdir() if d.is_dir() and d.name != "_learning-log"])
        if specs:
            for s in specs:
                meta = s / "meta.json"
                state = "unknown"
                if meta.is_file():
                    try:
                        m = json.loads(meta.read_text())
                        state = m.get("state", "unknown")
                    except json.JSONDecodeError:
                        state = "invalid-meta"
                print(f"- {s.name} — state: {state}")
        else:
            print("(none)")
    else:
        print(f"{spec_r} does not exist yet")
    print()

    # Learning log
    ll = spec_r / "_learning-log.md"
    if ll.is_file():
        print("## Learning Log")
        print(f"exists: {ll}")
        print(f"lines: {len(ll.read_text().splitlines())}")
    else:
        print("## Learning Log: (none)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
