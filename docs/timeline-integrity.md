# Timeline integrity

Each event contains a stable ID, sequence, UTC timestamp, event type, payload, previous record hash, and SHA-256 record hash. Canonical JSON serialization makes the digest deterministic.

Verification checks sequence continuity, duplicate IDs, previous-hash links, and record digests. This detects edits and discontinuities relative to a trusted checkpoint.

A hash chain alone does not authenticate an actor, prove timestamp truth, establish decision correctness, or protect the genesis checkpoint from replacement. For stronger auditability, sign checkpoints and store them independently.
