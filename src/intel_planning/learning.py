"""Evidence-backed, bounded learning from reviewed planning outcomes."""
from __future__ import annotations
import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import Iterable

_SHA256 = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True)
class LearningEvent:
    """One reviewed outcome linked to immutable source evidence."""
    attribute: str
    value: str
    accepted: bool
    evidence_sha256: str
    note: str = ""

    def __post_init__(self) -> None:
        """Reject incomplete or untraceable feedback."""
        if not isinstance(self.attribute, str) or not isinstance(self.value, str) or not self.attribute.strip() or not self.value.strip():
            raise ValueError("attribute and value must be non-empty")
        if not isinstance(self.accepted, bool):
            raise ValueError("accepted must be a boolean reviewed outcome")
        if not isinstance(self.note, str):
            raise ValueError("note must be text")
        if not _SHA256.fullmatch(self.evidence_sha256):
            raise ValueError("evidence_sha256 must be a lowercase SHA-256 digest")


class OutcomeLearner:
    """Aggregate explicit feedback into bounded recommendation confidence.

    Learning is advisory: callers may rank equally safe candidates, but must
    preserve hard risk rules, user overrides, and mandatory safeguards.
    """
    def __init__(self, events: Iterable[LearningEvent] = ()) -> None:
        """Initialize from validated events."""
        self.events = list(events)

    def record(self, event: LearningEvent) -> None:
        """Append one reviewed outcome without mutating earlier events."""
        if not isinstance(event, LearningEvent):
            raise TypeError("event must be a LearningEvent")
        self.events.append(event)

    def score(self, attribute: str, value: str) -> float:
        """Return a Laplace-smoothed acceptance rate in the range [0, 1]."""
        matching = [e for e in self.events if e.attribute == attribute and e.value == value]
        return (sum(e.accepted for e in matching) + 1) / (len(matching) + 2)

    def recommend(self, attribute: str, candidates: Iterable[str]) -> list[dict[str, object]]:
        """Rank candidates by feedback while exposing sample size and score."""
        rows = []
        for value in dict.fromkeys(candidates):
            matching = [e for e in self.events if e.attribute == attribute and e.value == value]
            rows.append({"value": value, "score": self.score(attribute, value),
                         "observations": len(matching),
                         "accepted": sum(e.accepted for e in matching)})
        return sorted(rows, key=lambda row: (-float(row["score"]), str(row["value"])))

    def to_jsonl(self) -> str:
        """Serialize append-only feedback records as JSON Lines."""
        return "\n".join(json.dumps(asdict(e), sort_keys=True) for e in self.events)

    @classmethod
    def from_jsonl(cls, source: str) -> "OutcomeLearner":
        """Load feedback, rejecting malformed or invalid records."""
        events = []
        for number, line in enumerate(source.splitlines(), 1):
            if not line.strip():
                continue
            try:
                events.append(LearningEvent(**json.loads(line)))
            except (TypeError, ValueError, json.JSONDecodeError) as exc:
                raise ValueError(f"invalid learning event on line {number}: {exc}") from exc
        return cls(events)

    @staticmethod
    def evidence_digest(payload: str) -> str:
        """Create a SHA-256 digest for reviewed outcome evidence."""
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()
