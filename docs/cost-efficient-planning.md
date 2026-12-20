# Smart Planning — Lightweight, Complete, Verified

**Get the smallest plan that is complete enough to implement safely.**

Smart Planning cuts out the waste — repeated repository reads, unnecessary skill activation, duplicated artifacts, oversized prompts, and speculative work — without weakening acceptance criteria or verification. The result is leaner context, faster decisions, and higher-confidence execution.

## Planning profiles — choose just enough analysis

Planning profiles control analysis depth. Always pick the lowest profile that covers the risk — a long request does not automatically mean deep analysis.

| Profile | Use | Minimum output |
|---|---|---|
| **micro** | One obvious, reversible, very-low-risk edit | Scope, one task, one acceptance check |
| **quick** | One bounded, low-risk change with known paths | Brief, ordered tasks, acceptance checks, focused tests, gaps |
| **standard** | Multi-file work or moderate uncertainty | Requirements, traceability, impact, dependencies, risks, verification |
| **deep** | Architecture, migration, broad integration, high uncertainty | Standard outputs plus alternatives, failure modes, simulation, staged verification |
| **critical** | High-consequence security, privacy, financial, compliance, continuity impact | Deep outputs plus threat analysis, independent review, recovery evidence, audit trail, go/no-go |

Tasking profiles control execution coordination independently:

| Profile | Coordination | Safeguard |
|---|---|---|
| **atomic** | One isolated task | Small diff and focused check |
| **sequential** | Dependency-ordered work | Verify prerequisites before dependent tasks |
| **parallel** | Independent work streams | Assign file ownership and run integration checks |
| **gated** | Human-approved phases | Approval and evidence at each checkpoint |

The `recommend_profiles(risk, scope, uncertainty)` helper is a transparent qualitative ruleset — not an ML prediction. Review its output against actual repository evidence.

## Context and cost controls — work lean, verify real

1. **Read only what governs your paths.** Root instructions plus only the nested instructions that govern affected paths.
2. **Record state before planning.** Branch, base commit, and dirty files.
3. **Search narrowly.** Open only relevant files and use line ranges — never dump whole files into prompts.
4. **Reuse fresh evidence.** Revalidate only after source, branch, or requirements change.
5. **Discover skills once per run.** Read at most three highly relevant skills; map each to a concrete task.
6. **Bound your prompts.** Use bounded metadata or excerpts — never full skill bodies or repository files.
7. **Group into hand-offs.** Group related work into component hand-offs; skip prompts for trivial tasks.
8. **Diagram only when it clarifies.** Dependencies, sequencing, architecture, or decisions — nothing decorative.
9. **Track cost proxies.** Files/bytes scanned, skills read, artifacts reused. Claim token savings only when measured.
10. **Keep a compact evidence index.** Path, symbol/line, finding, confidence, verified commit.

## Result tuning — polish before approval

A draft deserves a distinct refinement pass before it lands. The package exposes `ResultTuner` and the CLI exposes `intel-planning tune`.

| Profile | Deterministic behavior | Finding policy |
|---|---|---|
| **minimal** | Normalize line endings, trailing whitespace, excessive blank lines | Placeholders and required-heading gaps as warnings |
| **standard** | Minimal plus exact duplicate-bullet removal per section | Placeholders and required-heading gaps as warnings |
| **strict** | Standard cleanup | Unresolved TODO/TBD/FIXME markers and missing required headings as errors |

```bash
intel-planning tune docs/plans/specs/example/plan.md \
  --profile strict \
  --require-heading "Requirements" \
  --require-heading "Acceptance Criteria" \
  --require-heading "Verification" \
  --report .intel-planning/tuning-report.json
```

Writes to a sibling `.tuned.md` by default (source stays for comparison). Use `--output` for another destination. The JSON report records profile, whether error-level findings remain, deterministic changes, issue codes, and line numbers. The tuner does **not** synthesize missing sections, acceptance criteria, evidence, estimates, or decisions — resolve findings manually, then rerun lint and approval gates.

## Source evidence fingerprints — verify before you reuse

During ANALYZE, record branch, base commit, dirty state, and verified paths/symbols. Generate a SHA-256 manifest:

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

A missing or changed file fails verification. Mark dependent findings stale, re-analyze, and create a new manifest. Hash equality proves byte equality against the recorded manifest — not correctness, authorship, runtime behavior, or test success. Manifests contain paths and hashes, not file contents. Exclude secrets, env files, caches, and generated artifacts.

## Project decision memory — explicit, not automatic

Use `ProjectMemory` to append decisions with rationale, tags, evidence-manifest digest, and source-file hashes. Persist JSONL in a project-controlled location. Call `verify()` before searching or using entries. Before applying an old decision, re-verify its referenced manifest against the current checkout.

Memory is **not** automatic conversation capture. Never store credentials, secrets, personal data, or entire source files. Hash chaining detects tampering relative to a trusted copy — it does not authenticate the author or prove timestamp truth. Supersede by appending, never rewriting history.

## Requirement-to-implementation traceability — plan is not proof

Assign each requirement a stable `REQ-###` identifier with observable acceptance criteria.

| Requirement | Acceptance criteria | Plan tags | Implementation evidence | Test evidence | Status |
|---|---|---|---|---|---|
| REQ-001 | Observable pass/fail condition | PL-001 | path + symbol/commit | command + result | gap |

Statuses: **covered** (planned), **partial** (some criteria remain), **gap** (work/evidence missing), **blocked** (depends on unresolved decision), **deferred** (excluded from release), **verified** (implementation + test evidence passed). Covered means planned — only verified means implemented and independently checked.

For every requirement, consider:
- Happy path and expected output
- Invalid, missing, duplicate, and boundary inputs
- Authorization, tenancy, data isolation
- Persistence, retries, idempotency, concurrency
- Compatibility, migrations, rollback
- Observability, error handling, accessibility, performance
- Documentation, configuration, deployment, ownership

A task in a plan is not implementation evidence. Require code evidence and a test result, or document why a test is not applicable.

## Execution loop — seven steps to done

1. **Baseline:** branch, commit, dirty files, existing tests and known failures
2. **Plan:** requirements, alternatives, dependencies, acceptance criteria, risk-based tests
3. **Gate:** lint and approval before any source edits
4. **Execute:** one coherent task at a time, small diffs
5. **Verify:** focused tests, then integration, type, lint, and build checks
6. **Audit:** compare every requirement against implementation and test evidence
7. **Close:** record actual results, residual risks, follow-ups

Any blocked or unverified requirement prevents fully verified/done status. Report partial completion honestly.

## Follow-up quality — no disguised gaps

Each follow-up states: source requirement/task, evidence, impact, action, priority, owner, trigger, measurable acceptance condition. Separate release-blocking gaps, risk reduction, and optional enhancements. Never disguise a missing requirement as an optional follow-up.

## Output order — consistent, scannable

1. Decision and confidence
2. Requirement coverage and gaps
3. Recommended option and rejected alternatives
4. Phased tasks, dependencies, and verification
5. Risks, assumptions, and open questions
6. Cost controls and evidence
7. Follow-ups and completion gates

## Framework-neutral — no hidden dependencies

This repository does not establish a Ponytail-specific dependency or API. Do not invent an integration. If Ponytail is a named runtime, agent framework, or prompt component in the target project, first verify its exact package/API, version, lifecycle hook, input/output schema, and test harness. Until then, apply the framework-neutral profile, bounded-context, and output-budget rules above.

## Deprecation-aware planning and date reconciliation

Use [the deprecation lifecycle contract](../references/deprecation-lifecycle.md) whenever a feature, API, package, configuration, workflow or document is replaced or removed. Search all relevant plans, compare task dates against source dates, preserve provenance and expose conflicts. Use the `deprecated` tag for still-present tasks that depend on a feature scheduled for removal; link them to the replacement task. Keep execution status separate, preserve PL IDs/history, and never claim removal without branch/release evidence.

Record `announced_at`, `effective_from`, `removal_on`, `last_verified_at`, source and replacement. Use ISO 8601 with timezone for timestamps; use `unknown` rather than guessing. A planned removal date is not proof of completed removal.

## Project environment lens and role assignment

Before standard/deep planning, inspect manifests, lockfiles, toolchain versions, workspace layout, scoped agent instructions, entry points, tests, CI, deployment and architecture docs. Produce a compact environment snapshot with evidence paths and confidence labels. Do not infer the stack from folder names alone or expose secret values.

Assign each task a responsibility role and competency level (L1 guided through L4 lead/principal), then verify the actual agent/person and permissions. Map file families to primary/review roles, define exact file ownership, deliverables and test commands. Parallelize only independent work and never permit concurrent edits to the same file. See [Project Environment Lens and Role Matrix](../references/project-lens-and-roles.md).

## Bounded coding prompts and Ponytail-inspired execution

Use [the prompt contract](../references/prompt-ponytail.md): outcome, verified context, role/level, owned paths, constraints, acceptance criteria, dependencies, verification and return format. Send targeted excerpts, not full repositories or entire skills. Prefer existing project patterns and the smallest complete implementation. Keep tests, validation, accessibility, security and rollback safeguards. Track reliable token counts where available, otherwise cost proxies; compare rework and correctness before claiming efficiency gains.


## Workflow and delegation cost controls

Use the workflow matrix in [references/workflow-matrix.md](../references/workflow-matrix.md) to select only the lenses required by the change. Do not run every lens for every task.

- **Micro/quick:** inspect only touched paths, nearest tests, relevant instructions and one matching role profile.
- **Standard:** inspect dependency edges, relevant manifests, scoped instructions and all direct consumers; create a compact environment snapshot.
- **Deep/critical:** inspect transitive dependencies, migration/rollback paths, threat boundaries and independent review requirements.
- **Deprecation:** search aliases and dependent plans before editing; reconcile dates and replacement links before changing implementation.
- **Parallel delegation:** split by disjoint files and stable interfaces. If file ownership overlaps, use sequential execution instead.
- **Prompt reuse:** build one reusable project context capsule from verified manifests, commands and conventions; reference concise evidence paths rather than pasting repeated source excerpts.
- **Prompt trimming:** remove irrelevant repository history, unrelated files and duplicated instructions, never acceptance criteria, security constraints or verification steps.

Record cost proxies per work item: files and bytes inspected, skills read, prompt bytes/tokens when available, changed files, test commands, review cycles and rework. Compare equivalent tasks only. Smaller prompts count as improvement only when correctness and rework remain stable or improve.

## Deprecation as a planning workflow

Select DEPRECATION when a feature, API, package, configuration key, document or workflow is being retired. Use the deprecation lens to inspect source decisions, release dates, aliases, reverse dependencies and plans. Keep migration bridge tasks explicit. A plan that deletes a feature must trigger reconciliation of every active task that builds on it; dependent tasks receive lifecycle tags and replacement/dependency links rather than being silently deleted.


## Context intelligence and prompt compilation

Use the ContextAssembler to select verified context by priority. Required constraints remain present even when they exceed the budget; the result then reports an over-budget state. Optional omissions retain recovery handles within the returned in-memory bundle. This helper does not persist omitted content across sessions.

Use PromptCompiler to assemble Outcome, Constraints, Acceptance, and Verification before optional context. The minimal, standard, and comprehensive profiles use character budgets, not token limits. If required sections exceed the budget, split the task or raise the budget. Never truncate acceptance, security constraints, or verification to fit.

## Evaluation before optimization

Compare baseline and optimized workflows on equivalent tasks. Record provider-measured usage separately from character counts or tokenizer estimates. Track verified requirements, tests, regressions, rework, recovery success, and elapsed time. Do not claim savings without raw records and reproducible calculations. See the [evaluation and cost guide](evaluation-and-cost.md).
