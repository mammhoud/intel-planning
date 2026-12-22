# Evaluation, Quality, and Cost Accounting

## Goal
Measure whether a workflow completes the same engineering task with equal or better correctness, safety, and maintainability at lower measured cost. Cost alone is not success.

## Benchmark design
Freeze repository commit, task statement, requirements, model/provider, tool permissions, environment, and test suite. Compare baseline and optimized workflows on equivalent tasks. Repeat stochastic tasks and report medians, spread, exclusions, and task-level outcomes. Reject apparent savings if coverage falls, regressions rise, security checks are skipped, or rework increases.

## Metrics

| Dimension | Metrics |
|---|---|
| Cost | Provider-reported input/output/cache tokens and actual USD cost when available |
| Context | Bytes inspected/included/omitted, records recovered, stale-evidence invalidations |
| Execution | Tool calls, files changed, elapsed time, parallel workers |
| Quality | Requirements in scope/verified, tests executed/passed/failed, regressions, escaped defects |
| Rework | Reopened tasks, correction cycles, rollback/revert count |
| Reliability | Recovery requests/failures, cache busts, benchmark completion |

Do not substitute characters, estimated tokens, or local tokenizer estimates for provider invoices. Label every metric measured, estimated, or unknown.

## Schema extension
The v1.0 JSONL schema remains backward compatible. Optional context, quality, cost, cache, recovery, execution, and tags objects add richer evidence without fabricating historical values. Keep raw records, exact commit, and calculation code. Empty datasets remain Not measured.

## Decision gate
- Release-blocking requirements remain verified.
- Security, privacy, data integrity, and compatibility gates pass.
- Regression and rework rates do not worsen beyond agreed tolerance.
- Provider usage/cost evidence is reproducible.
- Recovery paths work for every lossy transformation.
- A rollback or disable path exists for runtime optimizations.

## Privacy and retention
Do not store prompts, code, file paths, or provider payloads in telemetry by default. Prefer aggregate counts and content-free identifiers. Make retention explicit, scope local recovery stores, and never upload omitted originals without explicit project policy and user approval.
