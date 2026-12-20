#!/usr/bin/env python3
"""spec_import.py — Restore a spec directory from a bundle made by spec_export.py.

Paths inside the bundle are validated: absolute paths, `..` segments, and
backslashes are rejected so a bundle can never write outside the target spec.

Usage:
  python3 spec_import.py bundle.json --into docs/plans/specs/
  python3 spec_import.py bundle.json --into docs/plans/specs/renamed-feature
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BUNDLE_VERSION = 1


def safe_relative(name: str) -> Path:
    """Validate a bundle path and return it as a relative Path."""
    p = Path(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name:
        raise ValueError(f"unsafe path in bundle: {name}")
    if not p.parts:
        raise ValueError("empty path in bundle")
    return p


def import_spec(bundle_path: Path, target: Path, force: bool = False) -> tuple[int, int]:
    """Write bundle files under target. Returns (written, skipped)."""
    data = json.loads(bundle_path.read_text())
    if data.get("bundle_version") != BUNDLE_VERSION:
        raise ValueError(
            f"unsupported bundle_version {data.get('bundle_version')} (expected {BUNDLE_VERSION})"
        )
    files = data.get("files")
    if not isinstance(files, dict):
        raise ValueError("bundle has no 'files' object")

    written = skipped = 0
    for name, content in files.items():
        rel = safe_relative(name)
        dest = target / rel
        if dest.exists() and not force:
            skipped += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)
        written += 1
    return written, skipped


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Restore a spec from a JSON bundle")
    parser.add_argument("bundle")
    parser.add_argument(
        "--into",
        required=True,
        help="Target directory. Created if missing; the feature name is used when it ends with /",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite existing files")
    args = parser.parse_args(argv)

    bundle_path = Path(args.bundle).resolve()
    if not bundle_path.is_file():
        print(f"Error: bundle not found: {bundle_path}", file=sys.stderr)
        return 1

    try:
        data = json.loads(bundle_path.read_text())
        target = Path(args.into)
        if args.into.endswith("/") or target.is_dir():
            target = target / str(data.get("feature") or bundle_path.stem)
        written, skipped = import_spec(bundle_path, target, args.force)
    except (ValueError, json.JSONDecodeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    print(f"Imported {written} files into {target} ({skipped} skipped)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
