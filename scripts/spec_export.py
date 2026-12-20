#!/usr/bin/env python3
"""spec_export.py — Bundle one spec directory into a single portable JSON file.

The bundle keeps every text file verbatim, so a spec can be moved between
branches, machines, or repositories without losing progress.md history.

Usage:
  python3 spec_export.py <spec-dir> [-o bundle.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BUNDLE_VERSION = 1
SKIP_DIRS = {"__pycache__", ".git"}
TEXT_SUFFIXES = {".md", ".json", ".txt", ".yaml", ".yml"}


def export_spec(spec_dir: Path) -> dict:
    """Read a spec directory into a bundle dict."""
    files: dict[str, str] = {}
    for path in sorted(spec_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel = path.relative_to(spec_dir).as_posix()
        files[rel] = path.read_text(errors="replace")
    return {
        "bundle_version": BUNDLE_VERSION,
        "feature": spec_dir.name,
        "exported_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "file_count": len(files),
        "files": files,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bundle a spec directory into JSON")
    parser.add_argument("spec_dir")
    parser.add_argument("-o", "--output", help="Output path (default: <feature>.spec.json)")
    args = parser.parse_args(argv)

    spec_dir = Path(args.spec_dir).resolve()
    if not spec_dir.is_dir():
        print(f"Error: spec directory not found: {spec_dir}", file=sys.stderr)
        return 1

    bundle = export_spec(spec_dir)
    if bundle["file_count"] == 0:
        print(f"Error: no text files found in {spec_dir}", file=sys.stderr)
        return 1

    out = Path(args.output) if args.output else Path(f"{spec_dir.name}.spec.json")
    out.write_text(json.dumps(bundle, indent=2) + "\n")
    print(f"Exported {bundle['file_count']} files from {spec_dir.name} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
