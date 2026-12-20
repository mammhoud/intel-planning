"""Append-only SHA-256 hash-chained planning timeline."""
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Iterable

GENESIS_HASH = "0" * 64


def _canonical(value: dict[str, Any]) -> bytes:
    """Return deterministic JSON bytes for hashing."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


@dataclass(frozen=True)
class TimelineRecord:
    """One immutable event in the execution history."""
    event_id: str
    sequence: int
    timestamp: str
    event_type: str
    payload: dict[str, Any]
    previous_hash: str
    record_hash: str

    def hash_input(self) -> dict[str, Any]:
        """Return the exact fields covered by the record digest."""
        return {"event_id": self.event_id, "sequence": self.sequence, "timestamp": self.timestamp,
                "event_type": self.event_type, "payload": self.payload,
                "previous_hash": self.previous_hash}


class HashChain:
    """Build, serialize, load, and verify an ordered hash chain."""
    def __init__(self, records: Iterable[TimelineRecord] = ()) -> None:
        """Initialize with optional records, which remain untrusted until verified."""
        self.records = list(records)

    def append(self, event_type: str, payload: dict[str, Any], *,
               event_id: str | None = None, timestamp: str | None = None) -> TimelineRecord:
        """Append an event and calculate its SHA-256 digest."""
        if not event_type.strip():
            raise ValueError("event_type must be non-empty")
        sequence = len(self.records) + 1
        previous = self.records[-1].record_hash if self.records else GENESIS_HASH
        record = TimelineRecord(event_id or f"EVT-{sequence:06d}", sequence,
            timestamp or datetime.now(timezone.utc).isoformat(), event_type, payload, previous, "")
        digest = hashlib.sha256(_canonical(record.hash_input())).hexdigest()
        record = TimelineRecord(**{**record.__dict__, "record_hash": digest})
        self.records.append(record)
        return record

    def verify(self) -> tuple[bool, str]:
        """Check sequence, unique IDs, previous hashes, and record digests."""
        previous, seen = GENESIS_HASH, set()
        for sequence, record in enumerate(self.records, 1):
            if record.sequence != sequence:
                return False, f"sequence discontinuity at {record.event_id}"
            if record.event_id in seen:
                return False, f"duplicate event ID: {record.event_id}"
            if record.previous_hash != previous:
                return False, f"previous hash mismatch at {record.event_id}"
            digest = hashlib.sha256(_canonical(record.hash_input())).hexdigest()
            if digest != record.record_hash:
                return False, f"record hash mismatch at {record.event_id}"
            seen.add(record.event_id)
            previous = record.record_hash
        return True, "chain verified"

    def to_jsonl(self) -> str:
        """Export records as JSON Lines."""
        return "\n".join(json.dumps(r.__dict__, sort_keys=True) for r in self.records)

    @classmethod
    def from_jsonl(cls, source: str) -> "HashChain":
        """Load JSONL records; call verify before trusting them."""
        return cls(TimelineRecord(**json.loads(line)) for line in source.splitlines() if line.strip())
