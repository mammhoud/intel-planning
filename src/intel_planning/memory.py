"""Hash-chained project decision memory linked to source evidence."""
from __future__ import annotations

import json
import re
from typing import Any, Iterable

from .timeline import HashChain, TimelineRecord
from .evidence import manifest_digest, verify_manifest

_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class ProjectMemory:
    """Maintain append-only decision notes with verifiable evidence references.

    Memory entries contain explicit decisions and source hashes, not copied
    source files or secrets. Loaded records are untrusted until verify() passes.
    """

    def __init__(self, records: Iterable[TimelineRecord] = ()) -> None:
        """Initialize memory from optional serialized timeline records."""
        self.chain = HashChain(records)

    def remember(
        self,
        decision: str,
        rationale: str,
        *,
        evidence_manifest_sha256: str,
        source_hashes: dict[str, str],
        tags: list[str] | None = None,
    ) -> TimelineRecord:
        """Append a decision linked to a manifest and its source-file digests."""
        if not decision.strip() or not rationale.strip():
            raise ValueError("decision and rationale must be non-empty")
        if not _SHA256.fullmatch(evidence_manifest_sha256):
            raise ValueError("evidence_manifest_sha256 must be a lowercase SHA-256 digest")
        if not source_hashes:
            raise ValueError("at least one source hash is required")
        for path, digest in source_hashes.items():
            if not isinstance(path, str) or not path.strip() or not isinstance(digest, str) or not _SHA256.fullmatch(digest):
                raise ValueError(f"invalid source hash for {path!r}")
        normalized_tags = tags or []
        if any(not isinstance(tag, str) or not tag.strip() for tag in normalized_tags):
            raise ValueError("tags must contain non-empty strings")
        payload: dict[str, Any] = {
            "decision": decision,
            "rationale": rationale,
            "evidence_manifest_sha256": evidence_manifest_sha256,
            "source_hashes": dict(sorted(source_hashes.items())),
            "tags": sorted(set(normalized_tags)),
        }
        return self.chain.append("memory.decision", payload)

    def remember_from_manifest(
        self,
        decision: str,
        rationale: str,
        manifest: dict[str, Any],
        *,
        tags: list[str] | None = None,
    ) -> TimelineRecord:
        """Append a decision using hashes extracted directly from its manifest."""
        files = manifest.get("files")
        if not isinstance(files, list) or not files:
            raise ValueError("manifest must contain file evidence")
        source_hashes: dict[str, str] = {}
        for item in files:
            if not isinstance(item, dict):
                raise ValueError("manifest contains an invalid file entry")
            path, digest = item.get("path"), item.get("sha256")
            if not isinstance(path, str) or not isinstance(digest, str):
                raise ValueError("manifest file entries require path and sha256")
            if path in source_hashes:
                raise ValueError(f"duplicate manifest path: {path}")
            source_hashes[path] = digest
        return self.remember(
            decision,
            rationale,
            evidence_manifest_sha256=manifest_digest(manifest),
            source_hashes=source_hashes,
            tags=tags,
        )

    def verify_against_manifest(
        self, root: str, manifest: dict[str, Any]
    ) -> tuple[bool, list[str]]:
        """Verify current files and confirm memory entries reference this manifest."""
        chain_valid, chain_message = self.verify()
        if not chain_valid:
            return False, [chain_message]
        files_valid, findings = verify_manifest(root, manifest)
        if not files_valid:
            return False, findings
        expected_digest = manifest_digest(manifest)
        expected_hashes = {
            item["path"]: item["sha256"] for item in manifest["files"]
        }
        linked = [
            record for record in self.chain.records
            if record.event_type == "memory.decision"
            and record.payload.get("evidence_manifest_sha256") == expected_digest
        ]
        if not linked:
            return False, ["no memory entries reference this evidence manifest"]
        mismatches = [
            record.event_id for record in linked
            if record.payload.get("source_hashes") != expected_hashes
        ]
        if mismatches:
            return False, [f"memory source hashes differ from manifest in {event_id}"
                           for event_id in mismatches]
        return True, ["memory chain and referenced source evidence verified"]

    def verify(self) -> tuple[bool, str]:
        """Verify sequence, linkage, and every memory event digest."""
        return self.chain.verify()

    def find(self, query: str) -> list[TimelineRecord]:
        """Return verified-chain entries whose decision or rationale match text."""
        if not self.verify()[0]:
            raise ValueError("memory chain must verify before searching")
        needle = query.casefold().strip()
        if not needle:
            raise ValueError("query must be non-empty")
        return [
            record for record in self.chain.records
            if needle in json.dumps(record.payload, ensure_ascii=False).casefold()
        ]

    def to_jsonl(self) -> str:
        """Serialize the memory timeline as JSON Lines."""
        return self.chain.to_jsonl()

    @classmethod
    def from_jsonl(cls, source: str) -> "ProjectMemory":
        """Load project memory; callers must verify before trusting its contents."""
        chain = HashChain.from_jsonl(source)
        return cls(chain.records)
