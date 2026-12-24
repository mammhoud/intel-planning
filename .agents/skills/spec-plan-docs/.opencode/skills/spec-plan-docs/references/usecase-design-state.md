# Use case and design state

"Design state" means two things in this skill, and both are tracked:

1. **Spec design state**: where a feature's spec is in its lifecycle (`draft` to `done`). Recorded in `meta.json` and in the `Status:` line of `usecase.md` and `plan.md`.
2. **Interaction design state**: the visible states of a component or flow (idle, loading, error...). Recorded as a state matrix inside `usecase.md`.

Contents: 1 Use case of this skill · 2 Spec lifecycle · 3 Transition rules · 4 Interaction state matrix ·
5 usecase.md writing guide · 6 Worked example

## 1. Use case of this skill (the skill's own use case)

```markdown
# Use Case: Plan a feature at the design state

- Feature: `spec-plan-docs`
- Actors: Developer (primary); coding agent running the skill (system); reviewer (approver)
- Goal: Turn a feature request into an approved, self-contained plan that an agent can execute
  without further questions, and end with project docs that match what was built.
- Preconditions: The repository is checked out; the agent can read it; the developer can approve.
- Main flow:
  1. Developer states the feature; the agent runs discovery and chooses the analysis engine.
  2. Agent analyzes agents, paths, code and docs and writes `analysis.md`.
  3. Agent writes `usecase.md` with a design section and EARS criteria (state: `designed`).
  4. Developer approves the use case (G1).
  5. Agent writes `plan.md` with phases and PL-tagged tasks, runs `lint_plan.py`, fixes findings (G2-G4).
  6. Developer approves the plan (state: `approved`).
  7. Agent executes tasks, verifying each (state: `in-progress`, then `verified`).
  8. Agent refactors the plan into project docs and records follow-ups (state: `documented`).
  9. Agent appends the learning log (state: `done`).
- Alternate flows:
  - A1 request too vague: agent asks at most three questions, then drafts.
  - A2 Graphify absent: agent falls back to `rg`/`git` and records `engine: grep`.
  - A3 plan rejected: state returns to `designed`; REFINE edits `plan.md` only.
  - A4 task blocked: task is `[!]`, state becomes `blocked` with a reason; other tasks continue if independent.
- Out of scope: Implementing follow-ups during FOLLOWUP mode; editing this skill without approval.

## Acceptance criteria

- WHEN the mode is PLAN THE SYSTEM SHALL write only spec files and the derived `graphify-out/` cache.
- WHEN a task path does not exist and is not marked `(new)` THE SYSTEM SHALL fail the lint and SHALL NOT present the plan.
- WHEN the plan is not approved THE SYSTEM SHALL NOT edit source code.
- WHEN a tag is allocated THE SYSTEM SHALL NOT reuse `PL-000`, a reserved tag or a tag already in use.
- WHEN Graphify is unavailable THE SYSTEM SHALL continue with text search and record the engine.
- WHEN every task is `[x]` and the gates pass THE SYSTEM SHALL set the state to `done`.
```

## 2. Spec lifecycle

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> designed: usecase.md + analysis.md written
  designed --> approved: G1 to G4 pass, developer approves
  approved --> in_progress: first task started
  in_progress --> verified: G5 every task verified or blocked
  verified --> documented: G6 and G7
  documented --> done: G8 learning log appended
  designed --> designed: plan rejected, REFINE
  draft --> blocked
  designed --> blocked
  approved --> blocked
  in_progress --> blocked
  blocked --> designed: unblocked
  done --> superseded: a newer spec replaces it
```

| State | Meaning | Writes allowed | Exit gate | Typical mode |
|---|---|---|---|---|
| `draft` | Intake and analysis under way | `usecase.md`, `analysis.md`, impact files | use case and design section written | PLAN |
| `designed` | Design section and EARS criteria exist; awaiting approval | spec files | G1 approved, then G2-G4 | PLAN, REFINE |
| `approved` | Plan is self-contained, lint passes, approved | none until EXECUTE starts | first task started | (wait) |
| `in-progress` | Tasks being executed | source code, `plan.md` status | G5 | EXECUTE |
| `verified` | Every task `[x]` or `[!]` with a reason | docs | G6, G7 | DOCUMENT, FOLLOWUP |
| `documented` | Docs merged, follow-ups recorded | learning log | G8 | DOCUMENT |
| `done` | Closed; may be archived | none | none | (archive) |
| `blocked` | A task or decision cannot proceed | `plan.md` remarks | unblock decision | any |
| `superseded` | Replaced by another spec | none | none | (archive) |

Compatibility: the original statuses map as `draft = draft`, `approved = approved`, `in-progress = in-progress or verified`, `done = documented or done`.

## 3. Transition rules

- Change state only when the exit gate holds; write the new state and date to `meta.json` `history` and to the `Status:` lines.
- Moving backwards is allowed only from `designed` (rejected plan) and from `blocked`.
- `approved` requires `scripts/lint_plan.py` to pass. Do not hand-wave this.
- State `done` may be followed by moving the folder to `docs/plans/specs/archive/<feature-slug>/` after approval.
- Never skip a state in `meta.json`; record each in `history` even when several happen in one session.

## 4. Interaction state matrix

Add this to the `Design` section of `usecase.md` for any UI or stateful flow. A state that cannot be reached by a test is a design bug.

```markdown
| State | Entered when | Shows | Allowed actions |
|---|---|---|---|
| idle | opens | initial content | edit, cancel |
| validation-error | submit with bad input | inline message | edit, cancel |
| submitting | valid submit | disabled controls, progress | none |
| success | server accepts | confirmation | close |
| failed | server or network error | error text, values kept | retry, cancel |
```

Rules: every row has a trigger and an exit; name states in the plan's tasks and tests with the same words; add rows for empty, loading, offline, permission-denied and partial-data where they apply; for `deep` profile add keyboard and focus behaviour per state.

## 5. usecase.md writing guide

- One actor, one goal per use case; split otherwise.
- Main flow is numbered and observable; alternate flows reference the step they branch from.
- Acceptance criteria use EARS: `WHEN <trigger> THE SYSTEM SHALL <response>`; add `AND SHALL NOT` for forbidden side effects. Use `WHILE <state>` for state-dependent behaviour and `IF <condition> THEN` for unwanted conditions.
- Every acceptance criterion maps to at least one task's `Verify` line; say which in the plan.
- `Out of scope` is mandatory; it is what stops scope creep.
- Plan-level remarks (`PL-000`) record decisions, constraints and risks with their reason.

## 6. Worked example

`examples/team-invitations/` is a complete, lint-clean spec at state `approved`: `meta.json`, `usecase.md` (with the six-state matrix), `analysis.md`, `plan.md` (12 tasks, 5 phases), `agent-impact.md`, `docs-impact.md`, `followups.md` and `prompts/PL-036.md`.
