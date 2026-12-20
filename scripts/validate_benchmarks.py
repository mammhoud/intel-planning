#!/usr/bin/env python3
"""Validate Intel Planning benchmark JSONL records against a versioned schema."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker


def validate_file(path: Path, schema_path: Path) -> list[str]:
    """Return line-specific JSON or schema validation diagnostics."""
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors: list[str] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {number}: invalid JSON: {exc.msg}")
            continue
        for error in validator.iter_errors(record):
            location = ".".join(str(part) for part in error.absolute_path) or "$"
            errors.append(f"line {number} {location}: {error.message}")
    return errors


def main() -> int:
    """Validate a benchmark JSONL file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--schema", type=Path, default=Path(__file__).resolve().parents[1] / "schemas/benchmark-run.schema.json")
    args = parser.parse_args()
    errors = validate_file(args.path, args.schema)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Validated benchmark records: {args.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
