# 09. Action logic — plan lifecycle diagram

This document defines the complete logic that intel-planning uses to handle every action that can be created using a spec plan. It covers every mode, every gate, every transition, and every failure path.

## 9.1 Overview

The intel-planning action logic follows a state-driven loop:

```
spec proposal → analyze → plan → approve → execute → document → follow-up → close
```

Every action originates from a `PL-###` tag defined in `plan.md`. No action runs outside the plan scope.

## 9.2 Full action flowchart

```mermaid
flowchart TD
    %% Start
    Start((Feature proposal)) --> INTAKE

    %% INTAKE mode
    INTAKE[INTAKE: feature brief<br/>actor, goal, success criteria] --> INTAKE_OK{Brief approved?}
    INTAKE_OK -- Yes --> ANALYZE
    INTAKE_OK -- No --> INTAKE[Revise brief]
    INTAKE_OK -- Block --> INTAKE_OK

    %% ANALYZE mode
    ANALYZE[ANALYZE: footprint, risks,<br/>constraints, decisions] --> ANALYZE_OK{Analysis accepted?}
    ANALYZE_OK -- Yes --> PLAN
    ANALYZE_OK -- No --> ANALYZE[Revise analysis]
    ANALYZE_OK -- Block --> ANALYZE_OK

    %% PLAN mode
    PLAN[PLAN: usecase.md + plan.md<br/>PL-### tags + gates G1-G4] --> LINT{lint_plan.py passes?}
    LINT -- Yes --> GATE1234{G1-G4 approved?}
    LINT -- No --> PLAN[Fix plan errors]
    LINT -- Block --> LINT

    %% G1-G4 gates
    GATE1234 -- Yes --> EXECUTE
    GATE1234 -- No --> PLAN[Re-plan]
    GATE1234 -- Block --> GATE1234

    %% DESIGN mode (optional, before execute)
    EXECUTE --> DESIGN{DESIGN mode?}
    DESIGN -- Yes --> DESIGN_MD[project-design.md +<br/>simulation.md]
    DESIGN -- Yes --> DESIGN_OK{Design accepted?}
    DESIGN_OK -- Yes --> EXECUTE_TAG[Execute PL-### tag]
    DESIGN_OK -- No --> DESIGN_MD[Revise design]
    DESIGN -- No --> EXECUTE_TAG

    %% EXECUTE mode - per tag
    EXECUTE_TAG[EXECUTE: implement PL-### tag<br/>update progress.md] --> TAG_OK{Tag verified complete?}
    TAG_OK -- Yes --> MORE_TAGS{More PL-### tags?}
    TAG_OK -- No --> EXECUTE_TAG[Fix implementation]
    TAG_OK -- Blocked --> BLOCKED{Resolve blocker}

    %% Loop through all tags
    MORE_TAGS -- Yes --> EXECUTE_TAG
    MORE_TAGS -- No --> DOCUMENT

    %% Blocker resolution
    BLOCKED -- Resolved --> EXECUTE_TAG
    BLOCKED -- Cannot resolve --> ESCALATE((Escalate / close blocked))

    %% DOCUMENT mode
    DOCUMENT[DOCUMENT: refactor plan into<br/>project docs per docs-impact.md] --> DOC_OK{Documentation accepted?}
    DOC_OK -- Yes --> FOLLOWUP
    DOC_OK -- No --> DOCUMENT[Revise docs]

    %% FOLLOWUP mode
    FOLLOWUP[FOLLOWUP: record leaf-task<br/>follow-ups in followups.md] --> FU_OK{Follow-ups complete?}
    FU_OK -- Yes --> CLOSE
    FU_OK -- No --> FOLLOWUP[Add follow-up]

    %% CLOSE mode
    CLOSE[CLOSE: _learning-log.md +<br/>meta.json done + archive] --> CLOSE_OK{Gates G5-G10 true?}
    CLOSE_OK -- Yes --> DONE((Spec closed & archived))
    CLOSE_OK -- No --> CLOSE[Complete remaining gates]

    %% REFINE mode (can branch from any approved plan)
    PLAN -.-> REFINE[REFINE: enhance plan.md only]
    REFINE --> LINT

    %% Error/stop states
    INTAKE_OK -.-> STOP((Stop: rejected))
    ANALYZE_OK -.-> STOP
    GATE1234 -.-> STOP
    TAG_OK -.-> STOP
    DOC_OK -.-> STOP
    CLOSE_OK -.-> STOP
    ESCALATE -.-> STOP

    classDef default fill:#f8fafc,stroke:#334155,stroke-width:2px
    classDef gate fill:#e2e8f0,stroke:#1e293b,stroke-width:2px
    classDef block fill:#fee2e2,stroke:#b91c1c,stroke-width:2px
    classDef done fill:#dcfce7,stroke:#166534,stroke-width:2px
    classDef start fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px

    class INTAKE_OK,ANALYZE_OK,LINT,GATE1234,DESIGN_OK,TAG_OK,DOC_OK,FU_OK,CLOSE_OK gate
    class BLOCKED block
    class DONE done
    class Start start
```

## 9.3 Mode reference table

| Mode | Input | Output | Stop condition | Gate |
|---|---|---|---|---|
| INTAKE | Feature proposal | Feature brief | Brief approved | — |
| ANALYZE | Feature brief | `analysis.md`, `agent-impact.md`, `docs-impact.md`, `skills-used.md` | Analysis accepted | — |
| PLAN | Analysis + tags | `usecase.md`, `plan.md` with `PL-###` tags | `lint_plan.py` passes | G1–G4 |
| DESIGN | Approved plan | `project-design.md`, `simulation.md` | Design accepted | G7 |
| EXECUTE | Approved plan | Source code changes per tag | All tags `done` or `blocked` | G5–G6 |
| DOCUMENT | Executed plan | Project docs per `docs-impact.md` | Docs accepted | G8 |
| FOLLOWUP | Executed plan | `followups.md` | Leaf follow-ups recorded | G9 |
| CLOSE | Completed plan | `_learning-log.md`, archive | All gates true | G10 |
| REFINE | Existing plan | Updated `plan.md` | Re-lint passes | — |
| AUTO | Feature proposal | All of the above | All gates true | All |

## 9.4 Tag lifecycle per PL-### tag

Each `PL-###` tag follows its own sub-lifecycle inside EXECUTE:

```
PL-### allocated in plan.md
    │
    ▼
not-started ──▶ in-progress ──▶ added/partial ──▶ done
    │              │              │           │
    │              │              │           ▼
    │              │              └──────▶ verified / blocked
    │              │
    └──────────────┴──────────────────────┴────▶ follow-up recorded
```

### Status transitions

| From → To | Condition |
|---|---|
| `not-started` → `in-progress` | Execution begins on the tag |
| `in-progress` → `added` | Implementation complete, ready for verification |
| `in-progress` → `partial` | Partial work done, cannot complete yet |
| `in-progress` → `blocked` | External dependency or decision required |
| `added` → `done` | Verification passes (code + test evidence) |
| `partial` → `done` | Remaining work completed and verified |
| `blocked` → `in-progress` | Blocker resolved |
| `done` → `reopened` | Verification failure or regression |
| `done` → `follow-up` | Leaf task complete, follow-up recorded |

## 9.5 Gate decision matrix

| Gate | Check | Pass condition | Fail action |
|---|---|---|---|
| G1 | Use case approved | `usecase.md` complete + stakeholder sign-off | Revise `usecase.md` |
| G2 | Plan linted | `lint_plan.py` passes with 0 errors | Fix plan errors |
| G3 | Agent impact | `agent-impact.md` Before/After complete | Complete impact analysis |
| G4 | Docs impact | `docs-impact.md` names target per doc change | Complete trace table |
| G5 | Tasks verified | All PL-### tags `done` or explicitly `blocked` | Execute remaining tags |
| G6 | Progress current | `progress.md` reflects Added/Not Added per tag | Update `progress.md` |
| G7 | Design complete | `project-design.md` + `simulation.md` exist | Create design artifacts |
| G8 | Docs refactored | Docs trace table rows marked `documented` | Complete documentation |
| G9 | Leaf follow-ups | `followups.md` records all leaf-task decisions | Add missing follow-ups |
| G10 | Learning log | `_learning-log.md` entry present | Write learning log |

## 9.6 Blocker and escalation logic

### Blocker states

```
Blocker detected
    │
    ├─▶ Resolvable within spec ──▶ document in progress.md ──▶ resume execution
    ├─▶ Requires external decision ──▶ record in followups.md ──▶ escalate to stakeholder
    └─▶ Cannot resolve ──▶ mark tag as blocked ──▶ close spec as blocked
```

### Escalation criteria

Escalate (rather than continue) when:
- A `PL-###` tag remains `blocked` for more than 2 planning cycles.
- A release-blocking gap (KPI-03) cannot be resolved within the current scope.
- Security, data-loss, or accessibility guardrails are at risk.
- The plan scope has changed such that `PL-###` tags no longer match requirements.

### Close-as-blocked

If escalation does not resolve the blocker:
1. Mark affected tags as `blocked` in `progress.md`.
2. Record the blocker reason and residual risk in `followups.md`.
3. Set `meta.json` state to `blocked` (not `done`).
4. Archive without G5–G10 passing.

## 9.7 Error handling across all actions

| Error type | Detection | Recovery |
|---|---|---|
| Lint failure | `lint_plan.py` returns non-zero | Fix plan errors, re-lint |
| Path not found | `rg` returns no results | Verify path, mark `(new)` or correct |
| Tag collision | `cross_spec_tags.py` reports duplicate | Re-allocate unique tag |
| Blocker persists | Tag stuck `blocked` > 2 cycles | Escalate or close as blocked |
| Verification failure | Test / evidence check fails | Move tag back to `partial` or `in-progress` |
| Gate not met | Gate check fails at close | Complete missing gate before archiving |

## 9.8 Non-negotiables for all actions

1. **No action outside plan scope** — every source change maps to a `PL-###` tag.
2. **No source edits in PLAN mode** — spec files only.
3. **No code change until lint passes** — `lint_plan.py` must return 0.
4. **No skip of gates** — all G1–G10 must be true for `done` status.
5. **No auto-install** — skills and MCP presets are offered, never auto-installed.
6. **Progress tracking mandatory** — `progress.md` updated after every EXECUTE tag.
7. **Blocker honesty** — report `blocked` status; never hide a stuck tag as `done`.

## 9.9 How to use this diagram

- **Planning a new feature**: follow Start → INTAKE → ANALYZE → PLAN → G1-G4 → EXECUTE.
- **Reviewing a stuck spec**: find where the flowchart stops (gate, blocker, or verification) and apply the recovery column.
- **Auditing a closed spec**: verify all gates G1–G10 are true and `_learning-log.md` exists.
- **Adding a new mode**: extend the flowchart with a new node and update the mode reference table.
