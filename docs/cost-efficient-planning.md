# Cost-Efficient Planning and Verification

## Objective

Produce the smallest plan that is complete enough to implement safely. Reduce repeated repository reads, unnecessary skill activation, duplicated artifacts, oversized prompts, and speculative work without weakening acceptance criteria or verification.

## Planning profiles

Planning profiles control analysis depth:

| Profile | Use | Minimum output |
|---|---|---|
| micro | One obvious, reversible, very-low-risk edit | Scope, one task, one acceptance check |
| quick | One bounded low-risk change with known paths | Brief, tasks, acceptance checks, focused tests, gaps |
| standard | Multi-file work or moderate uncertainty | Requirements, traceability, impact, dependencies, risks, verification |
| deep | Architecture, migration, broad integration, high uncertainty | Standard outputs plus alternatives, failure modes, simulation, staged verification |
| critical | High-consequence security, privacy, financial, compliance, continuity impact | Deep outputs plus threat analysis, independent review, recovery evidence, audit trail, go/no-go |

Tasking profiles control execution coordination independently:

| Profile | Coordination | Safeguard |
|---|---|---|
| atomic | One isolated task | Small diff and focused check |
| sequential | Dependency-ordered work | Verify prerequisites before dependent tasks |
| parallel | Independent work streams | Assign file ownership and run integration checks |
| gated | Human-approved phases | Approval and evidence at each checkpoint |

Choose the lowest planning profile that covers the risk. A long request does not imply deep analysis. Raise the profile when source evidence reveals greater impact, uncertainty, or hidden dependencies.

The `recommend_profiles(risk, scope, uncertainty)` helper is a transparent qualitative ruleset, not an ML prediction. Review its output against actual repository evidence.

## Context and cost controls

1. Read root instructions and only the nested instructions governing affected paths.
2. Record branch, base commit and dirty files before planning.
3. Search symbols and paths narrowly. Open only relevant files and use line ranges.
4. Reuse fresh evidence and decisions. Revalidate only after source, branch or requirements change.
5. Discover skills once per planning run. Read at most three highly relevant skills by default; map each to a concrete task.
6. Do not dump full skill bodies or repository files into prompts when bounded metadata or excerpts suffice.
7. Group related work into component hand-offs; do not generate prompts for trivial tasks.
8. Generate diagrams only when they clarify dependencies, sequencing, architecture or decisions.
9. Record cost proxies (files/bytes scanned, skills read, artifacts reused). Claim token savings only when measured.
10. Keep a compact evidence index: path, symbol/line, finding, confidence and verified commit.

## Post-generation result tuning

A draft should receive a distinct refinement pass before approval. The Python package exposes `ResultTuner` and the CLI exposes `intel-planning tune`.

| Profile | Deterministic behavior | Finding policy |
|---|---|---|
| minimal | Normalize line endings, trailing whitespace, and excessive blank lines | Report placeholders and required-heading gaps as warnings |
| standard | Minimal plus exact duplicate-bullet removal within each Markdown heading section | Report placeholders and required-heading gaps as warnings |
| strict | Standard cleanup | Treat unresolved TODO/TBD/FIXME markers and missing required headings as errors |

Example:

```bash
intel-planning tune docs/plans/specs/example/plan.md \
  --profile strict \
  --require-heading "Requirements" \
  --require-heading "Acceptance Criteria" \
  --require-heading "Verification" \
  --report .intel-planning/tuning-report.json
```

The command writes to a sibling `.tuned.md` file by default so the source artifact remains available for comparison. Use `--output` to choose another destination. The JSON report records the selected profile, whether error-level findings remain, deterministic changes, issue codes, line numbers where applicable, and character counts.

The tuner deliberately does not synthesize missing sections, acceptance criteria, implementation evidence, estimates, or decisions. Exact duplicate bullets are removed only within the same heading section. Review the output diff, resolve warnings/errors manually, then rerun normal plan lint, source evidence checks, and approval gates. A passing tuning report is not semantic correctness, implementation proof, or approval.

## Source evidence fingerprints

During ANALYZE, record the branch, base commit, dirty state, and verified paths/symbols. Once the relevant paths are known, generate a SHA-256 manifest:

```bash
intel-planning evidence snapshot --repo-root . \
  --paths src/path/to/module.py tests/path/to/test_module.py \
  --base-commit "$(git rev-parse HEAD)" \
  --analysis-id "feature-analysis-001" \
  --output .intel-planning/feature.evidence.json
```

Before reusing analysis:

```bash
intel-planning evidence verify --repo-root . \
  --manifest .intel-planning/feature.evidence.json
```

A missing or changed file makes verification fail. Mark dependent findings stale, re-analyze affected areas, and create a new manifest. Hash equality proves byte equality against the recorded manifest only; it does not prove correctness, authorship, runtime behavior, or test success. Manifests contain file paths and hashes, not file contents. Exclude secrets, environment files, caches, and generated artifacts.

## Project decision memory

Use `ProjectMemory` to append explicit decisions with rationale, tags, the evidence-manifest digest, and source-file hashes. Persist its JSONL output in a project-controlled location. On load, call `verify()` before searching or using entries. Before applying an old decision, re-verify its referenced manifest against the current checkout.

Memory is not automatic conversation capture. Never store credentials, secrets, personal data, or entire source files. Hash chaining detects tampering relative to a trusted copy/checkpoint; it does not authenticate the author or prove timestamp truth. Supersede decisions by appending a new record rather than silently rewriting history.

## Requirement-to-implementation traceability

Assign each requirement a stable REQ-### identifier and observable acceptance criteria.

| Requirement | Acceptance criteria | Plan tags | Implementation evidence | Test evidence | Status |
|---|---|---|---|---|---|
| REQ-001 | Observable pass/fail condition | PL-001 | path + symbol/commit | command + result | gap |

Statuses: covered, partial, gap, blocked, deferred, verified. Covered means planned. Only verified means implemented and independently checked.

For every requirement, consider:
- happy path and expected output;
- invalid, missing, duplicate and boundary inputs;
- authorization, tenancy and data isolation;
- persistence, retries, idempotency and concurrency;
- compatibility, migrations and rollback;
- observability, error handling, accessibility and performance;
- documentation, configuration, deployment and ownership.

A task existing in a plan is not implementation evidence. Require code evidence and a test result, or document why a test is not applicable.

## Execution loop

1. Baseline: branch, commit, dirty files, existing tests and known failures.
2. Plan: requirements, alternatives, dependencies, acceptance criteria and risk-based tests.
3. Gate: lint and approval before source edits.
4. Execute: one coherent task at a time with small diffs.
5. Verify: focused tests, then relevant integration, type, lint and build checks.
6. Audit: compare every requirement against implementation and test evidence.
7. Close: record actual results, residual risks and follow-ups.

Any blocked or unverified requirement prevents a fully verified/done status. Report partial completion honestly.

## Follow-up quality

Each follow-up states source requirement/task, evidence, impact, action, priority, owner, trigger and measurable acceptance condition. Separate release-blocking gaps, risk reduction and optional enhancements. Do not disguise a missing requirement as an optional follow-up.

## Output order

1. Decision and confidence.
2. Requirement coverage and gaps.
3. Recommended option and rejected alternatives.
4. Phased tasks, dependencies and verification.
5. Risks, assumptions and open questions.
6. Cost controls and evidence.
7. Follow-ups and completion gates.

## Ponytail / prompt-tail integration

This repository does not currently establish a Ponytail-specific dependency or API. Do not invent an integration. If Ponytail is a named runtime, agent framework or prompt component in the target project, first verify its exact package/API, version, lifecycle hook, input/output schema and test harness. Until then, apply the framework-neutral profile, bounded-context and output-budget rules above.
