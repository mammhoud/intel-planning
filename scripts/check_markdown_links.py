#!/usr/bin/env python3
"""Check repository-local Markdown links and image references."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
REF = re.compile(r"^\s*\[[^\]]+\]:\s*<?([^\s>]+)>?", re.MULTILINE)


def check_links(root: Path) -> list[str]:
    """Return diagnostics for missing local Markdown targets."""
    errors: list[str] = []
    fence = chr(96) * 3
    for source in sorted(root.rglob("*.md")):
        if any(p in {".git", ".venv", "node_modules", "dist", "build"} for p in source.parts):
            continue
        content = source.read_text(encoding="utf-8")
        content = re.sub(fence + r".*?" + fence, "", content, flags=re.DOTALL)
        for raw in LINK.findall(content) + REF.findall(content):
            target = raw.strip().split()[0].strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or target.startswith("//") or not parsed.path:
                continue
            destination = (source.parent / unquote(parsed.path)).resolve()
            try:
                destination.relative_to(root.resolve())
            except ValueError:
                errors.append(f"{source.relative_to(root)}: target escapes repository: {target}")
                continue
            if not destination.exists():
                errors.append(f"{source.relative_to(root)}: missing target: {target}")
    return errors


def main() -> int:
    """Run local Markdown link validation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors = check_links(args.root.resolve())
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("All local Markdown links and image references resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
