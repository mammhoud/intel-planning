# Plan template

Contents: 1 meta.json · 2 usecase.md · 3 plan.md · 4 Task fields · 5 Tag map and gates

Placeholders in `<angle brackets>` must be replaced; `lint_plan.py` fails on unresolved ones in `Paths`.
Allocate tags first: `python3 scripts/tags.py next -n <count>`.

## 1. meta.json

```json
{
  "feature": "<feature-slug>",
  "name": "<Human name>",
  "profile": "quick | standard | deep | custom",
  "state": "draft | designed | approved | in-progress | verified | documented | done | blocked | superseded",
  "mode": "PLAN",
  "created": "<YYYY-MM-DD>",
  "updated": "<YYYY-MM-DD>",
  "analysis_engine": "graphify | grep",
  "spec_root": "docs/plans/specs/<feature-slug>/",
  "tags": { "plan_level": "PL-000", "first": "PL-###", "last": "PL-###", "followups": [] },
  "gates": { "G1": false, "G2": false, "G3": false, "G4": false, "G5": false, "G6": false, "G7": false, "G8": false },
  "history": [ { "state": "draft", "date": "<YYYY-MM-DD>" } ]
}
```

Use today's date from the environment, not a copied one. Append to `history` on every state change.

## 2. usecase.md

```markdown
# Use Case: <Name>

- Feature: `<feature-slug>`
- Status: draft
- Profile: standard
- Actors:
- Goal:
- Preconditions:
- Main flow:
- Alternate flows:
- Out of scope:

## Design (state: draft)

<Interaction state matrix and contract decisions. See references/usecase-design-state.md.>

## Acceptance criteria

- WHEN <trigger> THE SYSTEM SHALL <response>.
- WHEN <trigger> THE SYSTEM SHALL <response> AND SHALL NOT <side effect>.

## Plan-level remarks

- PL-000: <decision, constraint or risk, with the reason>
```

## 3. plan.md

```markdown
# Plan: <Name>

## 0. Meta

- Feature: `<feature-slug>`
- Name: `<human name>`
- Profile: standard
- Status: draft
- Date: <YYYY-MM-DD>
- Spec root: `docs/plans/specs/<feature-slug>/`
- Analysis engine: graphify | grep

## 1. Summary

<One paragraph: what changes, why, what does not change.>

## 2. Agent and path impact

| Agent | Path | Change | Required update | Tag |
|---|---|---|---|---|
| `<agent-id>` | `<agent-def-path>` | `<change>` | `<update>` | PL-### |

Before:
- Agent IDs and definition paths
- Instruction scopes from the nearest AGENTS.md

After:
- Updated agent IDs or paths if moved
- Updated instruction scopes

## 3. Phase map

| Phase | Tags | Goal | Exit condition |
|---|---|---|---|
| P0 | PL-###–PL-### | Research and path guards | Paths, scopes and docs target verified |
| P1 | PL-###–PL-### | Core contract or data change | Type check or schema check passes |
| P2 | PL-###–PL-### | Implementation and integration | Feature works end to end |
| P3 | PL-###–PL-### | Verification and tests | New tests pass; existing tests unchanged |
| P4 | PL-###–PL-### | Documentation refactor and close | Docs merged, impact re-checked, learning log appended |

Rows must start with `| P<number> |`; every task's `Phase` must appear here. Drop or split phases to fit
the feature (a one-file change may need only P0, P2, P3, P4). The **first** phase is research and the **last** is close:
the linter excludes both when it computes leaf tasks.

## 4. Tasks

### Phase P0 — Research and path guards

<tasks, see section 4 of this template>

## 5. Tag map

| Tag | Phase | Task | Status | Docs |
|---|---|---|---|---|
| PL-### | P0 | <title> | [ ] | <doc that records it> |

## 6. Documentation impact

| Tag | Change | Existing doc | Action | Owner |
|---|---|---|---|---|
| PL-### | `<change>` | `<path found by discover.py>` | enhance in place / append / create | `<agent>` |

Discovery at PLAN time: `python3 scripts/discover.py --area <area> --tags <PL-a,PL-b>`; record the winning directory and the evidence.

## 7. Follow-up register

| Follow-up | Source leaf | Why | Related code | Suggested action | Priority |
|---|---|---|---|---|---|
| PL-### | PL-### | `<reason>` | `<code-path>` | `<action>` | P1-P3 |

## 8. Completion gates

- [ ] G1 use case approved
- [ ] G2 plan self-contained and tags mapped
- [ ] G3 agent/path impact complete
- [ ] G4 docs impact complete
- [ ] G5 every task verified or blocked
- [ ] G6 docs refactored and old docs enhanced
- [ ] G7 leaf tasks and follow-ups recorded
- [ ] G8 learning log appended
```

## 4. Task fields

````markdown
#### [ ] PL-### — <Task title>

- Feature: `<feature-slug>`
- Phase: P#
- Tags: `PL-###`
- Depends on: PL-### | none
- Paths: `<existing/path>`, `<new/path> (new)`
- Scope: all | <edition or package name>
- Change: <What changes, in enough detail to implement without reading anything else.>
- Sample:
  ```<lang>
  <concrete code, config, command or diff>
  ```
- Verify: <exact command or observable check>
- Remarks: <constraints that apply, copied from AGENTS.md or the analysis>
- Comments:
- Suggest:
- Enhancement:
- Follow-up: PL-### | none
````

Field rules (enforced by `lint_plan.py`):

| Field | Rule |
|---|---|
| Header | `#### [ ] PL-### — Title`; `[ ]` open, `[x]` done, `[!]` blocked (add a remark with the reason) |
| Tags | equals the header tag; the only place a tag is defined |
| Depends on | defined tags or `none`; no cycles |
| Paths | each path exists, or ends with `(new)` in the task that creates it; later tasks may name the same path without `(new)`; no `<placeholders>` |
| Scope | `all`, or the edition/package the task is limited to; replaces the old "Edition scope" field |
| Change, Sample, Remarks | never "see above", "see design.md" or "same as PL-###": repeat the context |
| Sample | one concrete snippet; `none` is allowed only for research or documentation tasks |
| Verify | a command or observable check; never TBD |
| Follow-up | explicit: a follow-up tag defined in the register or `followups.md`, or `none` |
| Remarks, Comments, Suggest, Enhancement | keep the keys even when empty (the linter warns when missing) |

## 5. Tag map and gates

The tag map must list every task exactly once with the same status as its checkbox. Update both together.
Gate meaning is in `SKILL.md`. Tick a gate only when its evidence exists, and mirror it in `meta.json`.
