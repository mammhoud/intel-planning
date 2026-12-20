# Deprecation Lifecycle and Plan Reconciliation

## Purpose

Deprecation is a controlled transition, not a synonym for deletion. Use this contract whenever a feature, API, package, configuration key, workflow, document, task, or integration is being replaced or removed.

## Required dates and evidence

Every deprecation record must distinguish these dates:

| Field | Meaning | Rule |
|---|---|---|
| `announced_at` | Date the deprecation decision was published | ISO 8601 date/time with timezone; cite the source |
| `effective_from` | Date consumers should begin migrating | Must not precede announcement unless documenting a retroactive decision |
| `removal_on` | Planned or actual removal date | Label as planned until verified in code/release |
| `last_verified_at` | Last date the status and evidence were checked | Set by the current review, not copied from source |
| `source_date` | Date on the source artifact (commit, release, issue, document) | Preserve the source's actual date and timezone |

Never infer a deprecation date from a file's current modification date, a task's due date, a branch name, or the date a planner discovered it. If dates conflict, record each source and flag the conflict. If a date is unavailable, write `unknown`; do not fabricate one.

## Lifecycle states

- `active`: supported and current.
- `deprecated`: replacement announced; old behavior remains available during a migration window.
- `sunset`: migration window ended or support is restricted; removal may still be pending.
- `removed`: absence verified in the target branch/release and supported by evidence.
- `superseded`: planning task or decision replaced by a newer canonical task/decision, without claiming code removal.
- `blocked`: lifecycle decision cannot proceed because a date, owner, compatibility rule, or approval is missing.

A `deprecated` tag is metadata and must not overwrite execution status. Keep both, e.g. `Status: in-progress` plus `Tags: [deprecated]`, or `Status: not-started` plus `Tags: [deprecated, superseded]`.

## Plan reconciliation rules

1. Search active, archived, and cross-feature plans for the feature/API/configuration name and known aliases.
2. Identify the canonical replacement/removal plan and its source decision.
3. Compare task dates: created/announced, start, due, effective, removal, last verified. Preserve date provenance.
4. If one plan removes a feature while another task builds on or maintains it, mark the dependent task `deprecated` and `blocked` or `superseded` as appropriate; link the replacement task.
5. Do not delete the task or its history. Preserve its ID, rationale, source, and relationship so traceability remains intact.
6. If the feature remains required until a migration completes, create explicit bridge tasks with owners, compatibility scope, and an end date.
7. Recompute dependencies and critical path after reconciliation. A task depending on a deprecated task must be re-pointed to the replacement or explicitly blocked.
8. If there is no approved removal decision, flag a conflict and request a decision; do not silently deprecate a requirement.
9. When implementation removal is verified, transition the lifecycle to `removed`, attach commit/release/test evidence, and retain the deprecation record.

## Task metadata

Add the following fields to task metadata or an adjacent `deprecations.md` register:

```yaml
id: PL-042
title: Migrate legacy export endpoint
status: in-progress
tags: [deprecated, migration]
lifecycle: deprecated
deprecation:
  subject: legacy-export-v1
  announced_at: "2026-10-02T10:00:00Z"
  effective_from: "2026-10-15"
  removal_on: "2027-03-01"
  last_verified_at: "2026-12-20"
  source: "docs/decisions/ADR-014.md"
  replacement: "PL-057"
  depends_on: ["PL-057"]
  reason: "V2 export endpoint is the supported replacement."
  removal_evidence: null
```

Dates above are illustrative only. Replace them with source-verified dates in real plans.

## Task status and tags

Use execution status for progress (`not-started`, `in-progress`, `done`, `blocked`) and lifecycle tags for meaning (`deprecated`, `sunset`, `removed`, `superseded`). Do not invent a new task status called `deprecated`.

## Review checklist

- [ ] Decision source and owner are identified.
- [ ] All relevant plans and aliases were searched.
- [ ] Dates are source-verified and timezone-aware where applicable.
- [ ] Conflicts between dates and plans are visible.
- [ ] Dependent tasks are tagged and linked to replacements.
- [ ] Migration/compatibility tasks have explicit exit criteria.
- [ ] No history or task IDs were silently deleted.
- [ ] Removal is only claimed after code/release evidence is checked.


## Automated plan-lint checks

The plan linter reads the lifecycle fields from a task's Markdown block or an indented snake_case metadata block. It validates:

- Lifecycle values and the matching lifecycle tag.
- Required announcement, effective, removal and last-verified dates.
- ISO-8601 date parsing; timestamps containing a time must include an explicit UTC offset or timezone.
- Announcement <= effective date <= removal date.
- Last-verified date is not in the future.
- Replacement points to a task defined in the same plan and cannot point to itself.
- A task marked removed includes removal evidence.

Unknown dates are warnings, not invented values. A plan with an unknown date must remain visibly uncertain and should not pass a human approval gate until the source is checked. The current linter verifies replacement IDs within one plan; cross-plan discovery still requires the repository-wide search and cross-spec tag/dependency review described above.

## Required DEPRECATION workflow

1. Run the environment and dependency lenses.
2. Search active and archived plans, docs, source, manifests, changelog and release records for the subject and aliases.
3. Record source-backed dates with provenance; distinguish a date-only value from a timestamp.
4. Create or identify one canonical replacement/removal task.
5. Tag dependent tasks in every affected plan and update their dependency links.
6. Add bridge/migration tasks where consumers cannot switch immediately.
7. Run the plan linter and cross-spec analysis.
8. Execute migration and removal in gated stages.
9. Verify target branch/release absence and attach commit, tests and release evidence.
10. Close only after all dependent plans and documentation are reconciled.
