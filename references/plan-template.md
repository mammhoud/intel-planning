# Plan Template

Template for `meta.json`, `usecase.md`, `analysis.md`, `plan.md` in intel-planning.

## meta.json schema

```json
{
  "feature": "<slug>",
  "name": "<human-readable name>",
  "state": "draft|designed|approved|in-progress|verified|documented|done|blocked|superseded",
  "profile": "quick|standard|deep|custom",
  "engine": "skill-discovery|rg",
  "skills": ["doc-writer", "writing-for-agents", "code-review"],
  "tags": { "first": "PL-001", "last": "PL-0NN" },
  "gates": {
    "G1_usecase_approved": false,
    "G2_plan_linted": false,
    "G3_agent_impact": false,
    "G4_docs_impact": false,
    "G5_tasks_verified": false,
    "G6_progress_current": false,
    "G7_project_design": false,
    "G8_docs_refactored": false,
    "G9_leaf_followups": false,
    "G10_learning_log": false
  },
  "history": [
    { "state": "draft", "at": "2026-12-20T00:00:00Z", "by": "agent", "note": "initial" }
  ],
  "created": "2026-12-20T00:00:00Z",
  "updated": "2026-12-20T00:00:00Z"
}
```

## usecase.md template

```markdown
# Use Case: <feature>

- **Feature:** `<slug>`
- **Name:** `<human-readable>`
- **Profile:** `standard`
- **State:** `designed`

## Actors

- Developer / AI agent
- Product owner
- Reviewer

## Goal

<What outcome must this produce?>

## Preconditions

- Root AGENTS.md read
- Nested AGENTS.md for planned paths read
- Installed skills probed via skills_probe.py

## Main Flow

1. Intake feature name, goal, out-of-scope
2. Analyze agents, paths, skills, project
3. Write usecase → analysis → plan → progress → project-design
4. Lint plan (lint_plan.py) → fix errors
5. Approve (G1-G4)
6. Execute tasks, update progress.md per PL-### tag
7. Design simulation (DESIGN mode): project-design.md + simulation.md
8. Refactor plan into project docs
9. Analyze leaf tasks → followups.md
10. Close: learning log, meta.json done, archive

## Alternate Flows

- A1: Skill not installed → offer `npx skills add` as optional task
- A2: Path conflict → renegotiate tag assignment
- A3: Lint failure → revise plan before approval

## Out of Scope

- Installing tools without approval
- Editing source code in PLAN mode
- Auto-editing SKILL.md files

## Design

### Interaction State Matrix

| State | Trigger | Next State | Action |
|-------|---------|------------|--------|
| draft | usecase written | designed | G1 approval |
| designed | plan written & linted | approved | G2-G4 approval |
| approved | execution starts | in-progress | load task AGENTS.md scope |
| in-progress | task verified | verified | update progress.md |
| verified | all tasks done | documented | Step 8 doc refactor |
| documented | docs accepted | done | G8-G10 |
| blocked | external dependency | in-progress | resolve blocker |

### Contract Decisions

- No graphify; skill-discovery + rg/git only
- Tags via scripts/tags.py (append-only, unique)
- Progress tracked in progress.md per PL-### tag
- Project design simulated in project-design.md + simulation.md

## EARS Acceptance Criteria

- [ ] E1: `usecase.md` exists with actors, goal, EARS criteria, design matrix
- [ ] E2: `analysis.md` has footprint, risks, constraints, decisions (each with "Verified how")
- [ ] E3: `agent-impact.md` has Before/After for all AGENTS.md scopes
- [ ] E4: `skills-used.md` lists active/disabled/recommended skills mapped to tasks
- [ ] E5: `plan.md` has PL-### tags, each task self-contained with all required fields
- [ ] E6: `progress.md` has Added/Not Added per PL-### tag
- [ ] E7: `lint_plan.py` passes with zero errors
- [ ] E8: (DESIGN mode) `project-design.md` and `simulation.md` exist
- [ ] E9: Docs enhanced per docs-impact.md trace table
- [ ] E10: `followups.md` records leaf-task follow-ups

## PL-000 Remarks

- Graphify removed in favor of skill discovery; references to graphify in docs should be treated as stale.
- Progress tracking is mandatory for every spec.
- Project design simulation is optional but recommended for complex features.

## Deprecation metadata contract

Task lifecycle is separate from execution status. Add optional `tags` and `deprecation` metadata when a task is affected by a deprecation:

```yaml
id: PL-042
status: blocked
tags: [deprecated, migration]
lifecycle: deprecated
deprecation:
  subject: <feature-or-contract>
  announced_at: <ISO-8601-or-unknown>
  effective_from: <ISO-8601-date-or-unknown>
  removal_on: <ISO-8601-date-or-unknown>
  last_verified_at: <ISO-8601-date>
  source: <decision-or-release-reference>
  replacement: PL-057
  depends_on: [PL-057]
  reason: <why-this-task-is-no-longer-current>
  removal_evidence: null
```

The dates above are placeholders, not example facts. Use source-verified values only. Do not use `deprecated` as an execution status. Keep the task ID and history; link it to the replacement/removal task. See `references/deprecation-lifecycle.md`.

## Project environment and role metadata

For standard/deep specs, include an environment snapshot in `analysis.md` or `environment.md`, with evidence paths, confidence, versions and checked date. Add a task assignment block:

```yaml
assignment:
  role: Backend Engineer
  level: L2
  owner: <verified-agent-or-person>
  permissions: <confirmed-tool-scope>
  owned_files: [src/path/module.py, tests/path/test_module.py]
  reviewer: <independent-reviewer>
  deliverables: [implementation, focused-tests, docs]
  verification: [<exact-command>]
```

If the owner, runtime or command is unknown, record it as unknown and create a discovery task. Never fabricate an agent identity, permission or test command.
