# Use Case Design State

## Lifecycle States

| State | Meaning | Exit Gate |
|-------|---------|-----------|
| `draft` | Spec being authored (usecase → analysis → plan) | G1: usecase approved → `designed` |
| `designed` | usecase.md approved; plan not yet written | G2: plan linted → `approved` |
| `approved` | Plan approved; ready to execute | Execution starts → `in-progress` |
| `in-progress` | Tasks being executed; progress.md updated | All tasks `[x]` → `verified` |
| `verified` | All tasks verified or blocked | Docs refactored → `documented` |
| `documented` | Project docs enhanced | Follow-ups recorded → `done` |
| `done` | Complete; archived | — |
| `blocked` | Waiting on external dependency/decision | Blocker resolved → `in-progress` |
| `superseded` | Replaced by newer spec | — |

## State Transitions

```
draft → designed → approved → in-progress → verified → documented → done
                 ↘ blocked (resolve) → in-progress
                 ↘ deprecated → superseded
```

## meta.json History

Each state change appends to `meta.json["history"]`:

```json
{
  "state": "designed",
  "at": "2026-12-20T10:00:00Z",
  "by": "agent",
  "note": "usecase approved at G1"
}
```

## Interaction State Matrix (for UI/stateful flows)

| State | Trigger | Next State | Agent Action |
|-------|---------|------------|--------------|
| idle | user invokes spec-plan-docs | idle | show mode options |
| idle | PLAN feature=<slug> | drafting | create spec dir, write usecase.md |
| drafting | lint passes | designed | request G1 approval |
| designed | APPROVE | approved | write plan.md, progress.md |
| approved | EXECUTE tag=PL-### | in-progress | implement task, update progress.md |
| in-progress | all tasks [x] | verified | run lint_plan.py again |
| verified | DOCUMENT mode | documented | enhance docs per docs-impact.md |
| documented | FOLLOWUP mode | done | write followups.md, learning log |
| any | BLOCKED | blocked | record blocker in Remarks |