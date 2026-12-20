#!/usr/bin/env python3
"""cross_spec_tags.py — Report PL-### tag usage across every spec.

Tags are unique *within* a spec, not across the repo. This script makes
cross-spec collisions visible so they are a deliberate choice, and suggests the
next free tag for a spec that is about to be extended.

Usage:
  python3 cross_spec_tags.py                 # report collisions
  python3 cross_spec_tags.py --json          # machine-readable
  python3 cross_spec_tags.py --next <spec>   # suggest the next free tag
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import spec_root  # noqa: E402

TAG_RE = re.compile(r"(?m)^#{2,3}\s+(PL-(\d{3}))\b")


def defined_tags(spec_dir: Path) -> set[str]:
    """Return the task tags defined in a spec's plan.md."""
    plan = spec_dir / "plan.md"
    if not plan.is_file():
        return set()
    return {m.group(1) for m in TAG_RE.finditer(plan.read_text(errors="ignore"))}


def scan(repo_root: Path) -> dict[str, dict[str, list[str]]]:
    """Map tag -> {spec: [specs...]} for every spec under the docs root."""
    root = spec_root(repo_root)
    usage: dict[str, list[str]] = defaultdict(list)
    for spec_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        for tag in sorted(defined_tags(spec_dir)):
            usage[tag].append(spec_dir.name)
    return {tag: {"specs": specs} for tag, specs in sorted(usage.items())}


def next_free(repo_root: Path, spec_dir: Path, count: int = 1) -> list[str]:
    """Return the next free tag numbers for a spec (ignores other specs)."""
    used = {int(t[3:]) for t in defined_tags(spec_dir)}
    n = max(used, default=0) + 1
    out: list[str] = []
    while len(out) < count:
        if n not in used:
            out.append(f"PL-{n:03d}")
        n += 1
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Report PL-### tag usage across specs")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument("--next", metavar="SPEC", help="Suggest the next free tag for a spec")
    parser.add_argument("-n", "--count", type=int, default=1)
    args = parser.parse_args(argv)

    repo_root = Path(args.repo_root).resolve()

    if args.next:
        spec_dir = Path(args.next)
        if not spec_dir.is_absolute():
            spec_dir = (spec_root(repo_root) / args.next).resolve()
        if not spec_dir.is_dir():
            print(f"Error: spec not found: {spec_dir}", file=sys.stderr)
            return 1
        print("\n".join(next_free(repo_root, spec_dir, args.count)))
        return 0

    usage = scan(repo_root)
    collisions = {tag: v["specs"] for tag, v in usage.items() if len(v["specs"]) > 1}

    if args.json:
        print(json.dumps({"usage": usage, "collisions": collisions}, indent=2))
        return 0

    print(f"Specs scanned: {len({s for v in usage.values() for s in v['specs']})}")
    print(f"Distinct tags: {len(usage)}")
    print(f"Collisions:    {len(collisions)}")
    for tag, specs in collisions.items():
        print(f"  {tag}: {', '.join(specs)}")
    if not collisions:
        print("  none — every tag is used by a single spec")
    return 0


if __name__ == "__main__":
    sys.exit(main())
