#!/usr/bin/env python3
"""tags.py — Allocate collision-free PL-### tags for spec plans.

Usage:
  python3 tags.py next -n 12          # allocate next 12 tags
  python3 tags.py used                 # list all used tags in a spec dir
  python3 tags.py check PL-001 PL-005  # verify specific tags are unused
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from _common import spec_root, find_docs_root  # noqa: E402

TAG_RE = re.compile(r"PL-(\d{3})")


def parse_tag(tag: str) -> int | None:
    m = TAG_RE.fullmatch(tag)
    return int(m.group(1)) if m else None


def collect_used_tags(spec_dir: Path) -> set[int]:
    """Scan all .md files under spec_dir for PL-### tags."""
    used: set[int] = set()
    if not spec_dir.is_dir():
        return used
    for p in spec_dir.rglob("*.md"):
        text = p.read_text(errors="ignore")
        for m in TAG_RE.finditer(text):
            used.add(int(m.group(1)))
    return used


def next_tags(spec_dir: Path, count: int) -> list[str]:
    """Allocate the next `count` unused PL-### tags."""
    used = collect_used_tags(spec_dir)
    allocated: list[str] = []
    n = 1
    while len(allocated) < count:
        tag = f"PL-{n:03d}"
        if n not in used and n != 0:  # PL-000 reserved
            allocated.append(tag)
            used.add(n)
        n += 1
        if n > 999:
            break
    return allocated


def main() -> int:
    parser = argparse.ArgumentParser(description="Allocate PL-### tags for spec plans")
    sub = parser.add_subparsers(dest="command", required=True)

    p_next = sub.add_parser("next", help="allocate next N tags")
    p_next.add_argument("-n", type=int, required=True, help="number of tags")
    p_next.add_argument("--spec", default=".", help="spec directory (default: cwd)")

    p_used = sub.add_parser("used", help="list all used tags in a spec dir")
    p_used.add_argument("--spec", default=".", help="spec directory")

    p_check = sub.add_parser("check", help="verify tags are unused")
    p_check.add_argument("tags", nargs="+", help="tag(s) to check")
    p_check.add_argument("--spec", default=".", help="spec directory")

    args = parser.parse_args()

    spec_dir = Path(args.spec).resolve()
    if not spec_dir.is_dir():
        # Try docs/plans/specs/<spec>
        alt = spec_root(Path.cwd()) / args.spec
        if alt.is_dir():
            spec_dir = alt
        else:
            print(f"Error: spec directory not found: {spec_dir}")
            return 1

    if args.command == "next":
        tags = next_tags(spec_dir, args.n)
        print("\n".join(tags))
    elif args.command == "used":
        used = collect_used_tags(spec_dir)
        if used:
            for n in sorted(used):
                print(f"PL-{n:03d}")
        else:
            print("(no PL-### tags found)")
    elif args.command == "check":
        used = collect_used_tags(spec_dir)
        problems = []
        for t in args.tags:
            n = parse_tag(t)
            if n is None:
                print(f"Invalid tag format: {t} (expected PL-###)")
                continue
            if n in used:
                problems.append(t)
        if problems:
            print(f"CONFLICT: already used: {', '.join(problems)}")
            return 1
        print("OK: all tags available")

    return 0


if __name__ == "__main__":
    sys.exit(main())
