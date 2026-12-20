# Context Intelligence and Recoverable Retrieval

## Purpose
Select the smallest evidence set that still supports a correct decision. This deterministic helper is not an autonomous repository crawler or a replacement for project discovery.

## Selection contract
1. Inspect repository state and governing instructions first.
2. Retrieve only relevant paths, symbols, tests, manifests, and history.
3. Represent each excerpt as a ContextItem with stable key, source, category, priority, and required flag.
4. Keep requirements, security constraints, compatibility rules, and verification instructions required.
5. Select optional context by descending priority with stable tie-breaking.
6. Give omitted records content-addressed recovery handles.
7. Rebuild the bundle when source hashes, branch, requirements, or project instructions change.

The Python helper works on explicitly supplied text. It does not scan the filesystem, persist omitted text, or provide cross-session recovery. Durable recovery is the host's responsibility and must follow its own access-control and retention policy.

## Fail-closed behavior
- Required context is never silently dropped. If required text exceeds budget, the bundle reports over_budget=true.
- Optional context may be omitted, but each omission has a recovery handle.
- Unknown handles raise KeyError.
- The fingerprint covers rendered included context only; it does not prove source authenticity or correctness.
- Never lossy-compress code, diffs, commands, security findings, test failures, or audit records.

## Example
```python
from intel_planning.context import ContextAssembler, ContextItem

bundle = ContextAssembler(max_characters=8_000).assemble([
    ContextItem("api-contract", "Authorization and response contract...", "docs/api.md",
                priority=100, required=True, category="contract"),
    ContextItem("focused-tests", "Relevant test excerpts...", "tests/test_api.py",
                priority=80, category="test"),
    ContextItem("old-notes", "Historical notes...", "notes/archive.md", priority=5),
])
print(bundle.content)
print(bundle.fingerprint)
for handle in bundle.omitted_handles:
    original = bundle.retrieve(handle)
```

The budget is measured in characters, not provider tokens. Token counts must come from a tokenizer or provider usage metadata.

## Context lenses and tags
Lenses: context, retrieval, freshness, provenance, recovery, privacy.

Tags:
- context:compact|balanced|comprehensive
- retrieval:targeted|dependency-aware|full-review
- recovery:available|required|not-needed
- freshness:current|stale|unknown
- provenance:source-backed|corroborated|inferred

These classify work; they do not replace status or evidence.
