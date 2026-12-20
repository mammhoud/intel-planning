# Cost-Efficient Planning and Verification

## Objective

Produce the smallest plan that is complete enough to implement safely. Reduce repeated repository reads, unnecessary skill activation, duplicated artifacts, oversized prompts, and speculative work without weakening acceptance criteria or verification.

## Profiles

| Profile | Use | Required output |
|---|---|---|
| quick | One bounded, low-risk change with known paths | brief, tasks, acceptance checks, gap list |
| standard | Cross-file feature or moderate uncertainty | spec artifacts, traceability, focused diagrams |
| deep | Security, migration, architecture, broad integration, high uncertainty | standard artifacts plus alternatives, risk analysis, simulation and staged verification |

Choose the lowest profile that covers the risk. Escalate only when evidence reveals complexity. A long request is not automatically a deep project.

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
