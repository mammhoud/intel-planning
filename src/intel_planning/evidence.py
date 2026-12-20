"""Content fingerprints for reproducible planning evidence.

The manifest stores paths, byte sizes, and SHA-256 digests only. It never
copies source contents, credentials, or environment values into the manifest.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA_VERSION = 1


def _safe_file(root: Path, relative_path: str) -> Path:
    """Resolve a repository-relative file and reject paths outside the root."""
    base = root.resolve()
    candidate = (base / relative_path).resolve()
    if candidate == base or base not in candidate.parents:
        raise ValueError(f"path escapes repository root: {relative_path}")
    if not candidate.is_file():
        raise FileNotFoundError(relative_path)
    return candidate


def sha256_file(path: str | Path) -> str:
    """Return the SHA-256 digest of a file using bounded-memory reads."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot_files(
    root: str | Path,
    paths: list[str],
    *,
    base_commit: str | None = None,
    analysis_id: str | None = None,
) -> dict[str, Any]:
    """Create a deterministic evidence manifest for selected repository files.

    Paths are sorted for stable output. The manifest records metadata and
    content hashes, not source contents. Missing paths fail fast so an
    incomplete snapshot cannot silently look complete.
    """
    base = Path(root).resolve()
    if not paths:
        raise ValueError("at least one path is required")
    if len(set(paths)) != len(paths):
        raise ValueError("evidence paths must be unique")
    entries = []
    for relative in sorted(paths):
        file_path = _safe_file(base, relative)
        entries.append({
            "path": relative,
            "size_bytes": file_path.stat().st_size,
            "sha256": sha256_file(file_path),
        })
    return {
        "schema_version": SCHEMA_VERSION,
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "base_commit": base_commit,
        "analysis_id": analysis_id,
        "files": entries,
    }


def manifest_digest(manifest: dict[str, Any]) -> str:
    """Hash a manifest's canonical JSON representation."""
    canonical = json.dumps(
        manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def verify_manifest(
    root: str | Path, manifest: dict[str, Any]
) -> tuple[bool, list[str]]:
    """Compare current files with a manifest and return actionable findings."""
    if manifest.get("schema_version") != SCHEMA_VERSION:
        return False, ["unsupported or missing evidence manifest schema_version"]
    files = manifest.get("files")
    if not isinstance(files, list) or not files:
        return False, ["manifest contains no file evidence"]
    findings: list[str] = []
    seen: set[str] = set()
    for item in files:
        if not isinstance(item, dict):
            findings.append("manifest contains a non-object file entry")
            continue
        relative = item.get("path")
        if not isinstance(relative, str) or not relative:
            findings.append("manifest contains an invalid file path")
            continue
        if relative in seen:
            findings.append(f"duplicate manifest path: {relative}")
            continue
        seen.add(relative)
        try:
            path = _safe_file(Path(root), relative)
        except (ValueError, FileNotFoundError) as exc:
            findings.append(f"{relative}: {exc}")
            continue
        expected_hash = item.get("sha256")
        if not isinstance(expected_hash, str) or len(expected_hash) != 64:
            findings.append(f"{relative}: invalid SHA-256 value in manifest")
            continue
        actual = sha256_file(path)
        if actual != expected_hash:
            findings.append(f"{relative}: SHA-256 mismatch")
        if path.stat().st_size != item.get("size_bytes"):
            findings.append(f"{relative}: file size mismatch")
    return not findings, findings or ["all recorded file fingerprints match"]


def write_manifest(manifest: dict[str, Any], output: str | Path) -> None:
    """Write a human-readable UTF-8 JSON evidence manifest."""
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def read_manifest(source: str | Path) -> dict[str, Any]:
    """Load a JSON evidence manifest from disk."""
    value = json.loads(Path(source).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("evidence manifest must be a JSON object")
    return value
