# Workflow Matrix and Attribute-Driven Planning

## Workflow selection

Choose a workflow from the work's change shape, not from habit. Planning depth and execution coordination remain independent.

| Workflow | Trigger | Required lens | Tasking | Exit evidence |
|---|---|---|---|---|
| DISCOVERY | Unknown repository or project context | environment, instructions, manifests, ownership | sequential | environment snapshot and unknowns |
| FEATURE | New behavior | requirements, architecture, files, tests | sequential/parallel | REQ coverage and acceptance tests |
| CHANGE | Existing behavior modification | dependency, compatibility, regression | atomic/sequential | before/after contract and tests |
| DEPRECATION | Feature/API/package/config retirement | lifecycle, dates, aliases, dependent plans | gated/sequential | source-backed dates, replacement graph, removal proof |
| MIGRATION | Data/API/runtime transition | schema, consumers, rollback, bridge period | gated/sequential | forward/backward migration and rollback evidence |
| REFACTOR | Internal structure change | call graph, public contracts, tests | atomic/sequential | behavior parity and regression suite |
| INCIDENT | Production failure or security event | blast radius, logs, recovery, threat model | gated | containment, root cause, recovery validation |
| DOCS | Documentation-only work | source-of-truth, audience, links, examples | parallel if independent | link check and source consistency |
| RELEASE | Versioning or publication | changelog, artifacts, provenance, compatibility | gated | reproducible artifacts and release record |
| CLOSEOUT | Finish or archive a plan | all tags, evidence, unresolved follow-ups | sequential | gates, learning log, archive record |

## Attribute lenses

A lens is a repeatable inspection question set. Activate only lenses relevant to the work and record their evidence.

- environment: runtime, manifests, lockfiles, CI, commands, deployment.
- architecture: entrypoints, modules, boundaries, data flow, public contracts.
- dependency: imports, package graph, API consumers, reverse dependencies, task dependencies.
- deprecation: aliases, source decision, announcement/effective/removal dates, replacement, dependent tasks.
- security: trust boundaries, authz, secrets, data exposure, threat cases.
- data: schemas, ownership, lineage, migration, idempotency, retention.
- quality: tests, fixtures, lint, types, build, coverage and known failures.
- operations: CI/CD, observability, deployment, rollback, feature flags.
- accessibility: keyboard, semantics, contrast, screen-reader behavior.
- documentation: canonical docs, stale references, links, examples, release notes.
- cost: context bytes, files inspected, skills read, prompt size, rework and test effort.
- context: source relevance, required/optional classification, freshness, provenance, omission handles and recovery.
- retrieval: targeted paths, dependency-aware expansion, evidence fingerprints and stale-context invalidation.
- prompt: required sections, character budget, optional context priority, and explicit over-budget state.
- evaluation: baseline parity, provider-measured usage, regression/rework, cache behavior and recovery reliability.
- privacy: sensitive-data exclusion, telemetry scope, retention, and explicit approval for durable payload storage.

## Tag taxonomy

Use stable IDs for identity and tags for classification. Tags never replace task status.

| Namespace | Examples | Meaning |
|---|---|---|
| lifecycle | active, deprecated, sunset, removed, superseded | lifecycle of a feature or task |
| priority | p0, p1, p2, p3 | urgency; define scale per project |
| risk | risk:low, risk:medium, risk:high, risk:critical | impact if wrong |
| work | feature, bug, refactor, migration, docs, security, release | work type |
| confidence | evidence:confirmed, evidence:inferred, evidence:unknown | evidence quality |
| coordination | atomic, sequential, parallel, gated | execution coordination |
| ownership | role:backend, role:qa, role:platform | responsibility profile |
| state signal | blocked, needs-decision, needs-review, external-dependency | workflow signals |
| context | context:compact, retrieval:targeted, recovery:available | context selection and recovery policy |
| prompt | prompt:minimal, prompt:standard, prompt:comprehensive | compilation profile; character budgets are not token counts |
| optimization | optimization:retrieval, optimization:prompt, optimization:cache | optimization surface, not proof of savings |
| evaluation | eval:required, eval:passed, eval:regression | evaluation gate and outcome |
| execution | execution:local, execution:agent, execution:parallel | execution mode |
| cost | cost:measured, cost:estimated, cost:unknown | measurement confidence, never a fabricated value |

Do not encode volatile dates, names, branch IDs or free-form prose as tags. Store those in structured fields. Avoid near-duplicate synonyms.

## Attribute contract for every delegated task

Every task should carry the applicable subset of:

- id, title, status, tags, priority, risk, workflow
- lenses, role, level, owner, reviewer, permissions
- owned_files, excluded_files, depends_on, replacement_for
- acceptance, verification, evidence, due_date, last_verified_at

Unknown attributes remain unknown and become discovery tasks when material. Do not fill gaps with plausible guesses.

## Delegation workflow

1. Discover project facts and scoped instructions.
2. Select workflow and lenses from evidence.
3. Split requirements into stable REQ IDs and PL tasks.
4. Match each task to a role and level; confirm actual owner and permissions.
5. Assign exclusive file ownership and explicit exclusions.
6. Parallelize only independent tasks with frozen interfaces.
7. Require delegates to return paths, decisions, exact commands/results, evidence and residual risks.
8. Integrate through one lead, run cross-boundary tests, update traceability and timeline.
9. Reconcile deprecated/superseded tasks before closeout.
10. Close only when required gates and evidence are present.

## Workflow change rules

If task attributes change, record the change in task history, identify affected dependencies, and re-run the relevant lens. Changes to workflow, risk, role, owned_files, depends_on, replacement_for or lifecycle always trigger plan re-lint and impact review. Changes to acceptance criteria invalidate prior verification until rerun.


## Automatic selection contract

The default planning path uses intel_planning.selector.select_attributes to select workflow, lenses, planning/tasking/prompt profiles and tags. Supply verified changed paths and observed repository signals. Explicit user choices override inference.

- Workflow: weighted task phrases plus path evidence; ambiguous ties lower confidence.
- Lenses: union of workflow-required lenses, task/repository signals and changed-file families.
- Profiles: risk/scope/uncertainty rules from recommend_profiles.
- Prompt profile: derived from planning depth unless explicitly supplied.
- Tags: generated from selected attributes, never status. Multiple changed files do not imply independent work streams; use sequential coordination unless disjoint ownership and independence are evidenced.
- Review: required for weak confidence, high/critical risk, or unresolved material facts.

Never treat an inferred attribute as a repository fact. Re-run selection after relevant attribute changes and invalidate stale approvals. See ../docs/automatic-selection.md.
