# Timeline integrity

## Purpose

The hash-chained timeline provides a tamper-evident record of decisions and task execution in intel-planning workflows. It ensures that once a task state or decision is recorded, any subsequent modification can be detected.

## Record structure

Each timeline event contains:

| Field | Description | Example |
|---|---|---|
| `id` | Stable unique identifier | `EVENT-001` |
| `sequence` | Monotonically increasing integer | `1` |
| `timestamp` | UTC ISO-8601 | `2026-12-20T10:00:00Z` |
| `event_type` | Category of event | `task.completed` |
| `payload` | Event-specific data | `{"task_id": "PL-001"}` |
| `previous_hash` | SHA-256 of previous record | `a3f5...` |
| `record_hash` | SHA-256 digest of this record | `b7c2...` |

Canonical JSON serialization makes digests deterministic — the same event always produces the same hash.

## Verification

The verification algorithm checks:

1. **Sequence continuity** — no gaps or duplicates in the sequence.
2. **Duplicate IDs** — no event ID appears twice.
3. **Previous-hash links** — each record's `previous_hash` matches the preceding record's `record_hash`.
4. **Record digests** — each `record_hash` is correctly computed from its content.

Any mismatch indicates edits, deletions, or insertions relative to a trusted checkpoint.

## What the timeline does NOT do

| Claim | Reality |
|---|---|
| Authenticate an actor | Hash chain does not prove who created an event. |
| Prove timestamp truth | UTC timestamps can be falsified locally. |
| Establish decision correctness | A recorded decision can still be wrong. |
| Protect genesis checkpoint | The first record can be replaced if unprotected. |

For stronger auditability:
- **Sign checkpoints** with a trusted key.
- **Store checkpoints independently** (off-chain, separate repository, or signed archive).
- **Record actor identity** in the payload when available.

## Usage

```python
from intel_planning.timeline import HashChain

timeline = HashChain()
timeline.append("task.completed", {"task_id": "PL-001", "state": "verified"})
is_valid = timeline.verify()
print(is_valid)  # True or raises on tampering
```

## Source evidence and project memory

The timeline protects the ordering and contents of recorded events. It does not, by itself, prove that the source code discussed in an event is still unchanged. Use the separate evidence manifest API for that:

```bash
intel-planning evidence snapshot --repo-root . \
  --paths src/path/to/module.py tests/path/to/test_module.py \
  --base-commit "$(git rev-parse HEAD)" \
  --output .intel-planning/analysis.evidence.json

intel-planning evidence verify --repo-root . \
  --manifest .intel-planning/analysis.evidence.json
```

The manifest records each selected path, byte size, and SHA-256 digest. A mismatch or missing path means the related analysis should be treated as stale. The digest proves byte equality with the manifest, not correctness, authorship, or test success.

Project decision memory uses the same hash-chained timeline structure but stores explicit decisions and references to evidence manifests/source hashes. Verify the memory chain before searching it, then re-verify the referenced manifest against the current checkout before applying an old decision. Do not store secrets, credentials, personal data, or source contents in memory entries.

## Usage in PL-### tasks

Every EXECUTE task should append a timeline event:
- Task started → `task.started`
- Task verified → `task.completed`
- Task blocked → `task.blocked`
- Task reopened → `task.reopened`

Timeline events are recorded in `progress.md` Evidence cells and in the spec's `_learning-log.md`.

## Non-negotiables

- Always verify chain integrity before trusting historical records.
- Never treat timeline order as proof of causality.
- Sign checkpoints before releasing to production environments.
