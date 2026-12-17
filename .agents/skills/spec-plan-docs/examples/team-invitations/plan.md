# Plan: Team invitations

## 0. Meta

- Feature: `team-invitations`
- Name: `Team invitations`
- Profile: standard
- Status: approved
- Date: 2026-12-16
- Spec root: `docs/plans/specs/team-invitations/`
- Analysis engine: graphify (graph at HEAD)

## 1. Summary

Admins can invite a person from `TeamPage` through a new `InviteDialog`. The existing
`invite(email, role)` API function gains a typed result so the dialog can tell "sent" from
"duplicate". The dialog implements six explicit interaction states. The change is additive,
adds no dependencies, and ends with the first tests for `invite` and the dialog, plus a merge
of the usage guide into `docs/plans/frontend/team-ui.md`.

## 2. Agent and path impact

| Agent | Path | Change | Required update | Tag |
|---|---|---|---|---|
| `build` | `src/features/team/InviteDialog.tsx` | add file inside an existing AGENTS.md scope | none | PL-036 |
| `build` | `src/api/teamApi.ts` | edit return type | none | PL-035 |
| `team/reviewer` | `.opencode/agents/team/reviewer.md` | none (edit denied) | do not target with edit prompts | PL-032 |

Before:
- Scopes: `AGENTS.md` (root), `src/features/team/AGENTS.md` (no new dependencies, TeamPage styling).
- Agent IDs: `team/reviewer`.

After:
- Same agent IDs; `src/features/team/AGENTS.md` now also governs the two new files.

## 3. Phase map

| Phase | Tags | Goal | Exit condition |
|---|---|---|---|
| P0 | PL-032–PL-034 | Research and path guards | Scope, component status and docs target verified |
| P1 | PL-035 | Core contract | `invite` returns `InviteResult`; `tsc` passes |
| P2 | PL-036–PL-038 | Implementation and integration | Dialog renders all six states inside `TeamPage` |
| P3 | PL-039–PL-040 | Verification and tests | New tests pass; existing tests unchanged |
| P4 | PL-041–PL-043 | Documentation refactor and close | Docs merged, impact re-checked, learning log appended |

## 4. Tasks

### Phase P0 — Research and path guards

#### [ ] PL-032 — Verify agent instruction scope

- Feature: `team-invitations`
- Phase: P0
- Tags: `PL-032`
- Depends on: none
- Paths: `AGENTS.md`, `src/features/team/AGENTS.md`, `.opencode/agents/team/reviewer.md`, `opencode.json`
- Scope: all
- Change: Read the four files. Record in `agent-impact.md` the instruction text that applies to `src/features/team/`, the `edit` permission of `team/reviewer`, and whether the `opencode.json` instruction globs cover the two new files.
- Sample: none
- Verify: `agent-impact.md` has "Before" and "After" sections and names `edit: deny` for `team/reviewer`.
- Remarks: The scoped AGENTS.md forbids new dependencies; this drives the hand-built dialog decision.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: none

#### [ ] PL-033 — Confirm InviteDialog is absent (ADD)

- Feature: `team-invitations`
- Phase: P0
- Tags: `PL-033`
- Depends on: PL-032
- Paths: `src/features/team/`
- Scope: all
- Change: Search for a component named `InviteDialog` by name and by export. Record `FOUND` with its path, or `ADD`. Never assume.
- Sample: `graphify def InviteDialog` (or `rg "InviteDialog" src`) should print nothing.
- Verify: `rg "InviteDialog" src` prints no definition; result recorded as `ADD` in `analysis.md`.
- Remarks: A graph miss is only a lead, so the `rg` check is the proof.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: none

#### [ ] PL-034 — Locate the documentation target

- Feature: `team-invitations`
- Phase: P0
- Tags: `PL-034`
- Depends on: PL-032
- Paths: `docs/plans/frontend/team-ui.md`
- Scope: all
- Change: Run `python3 .opencode/skills/spec-plan-docs/scripts/discover.py --area frontend --tags PL-030,PL-031`; confirm `docs/plans/frontend/team-ui.md` ranks first and record it in `docs-impact.md`.
- Sample: none
- Verify: `docs-impact.md` names `docs/plans/frontend/team-ui.md` as the merge target.
- Remarks: Merge into the existing doc; do not create a duplicate.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: none

### Phase P1 — Core contract

#### [ ] PL-035 — Type the invite result

- Feature: `team-invitations`
- Phase: P1
- Tags: `PL-035`
- Depends on: PL-033
- Paths: `src/api/teamApi.ts`
- Scope: all
- Change: Add `export interface InviteResult { status: "sent" | "duplicate"; email: string; role: string }` and make `invite(email, role)` return `Promise<InviteResult>` with `status: "sent"`. Keep the function name and argument order unchanged (PL-000: additive).
- Sample:
  ```ts
  export interface InviteResult { status: "sent" | "duplicate"; email: string; role: string }
  export async function invite(email: string, role: string): Promise<InviteResult> {
    return { status: "sent", email, role };
  }
  ```
- Verify: `pnpm exec tsc --noEmit` passes.
- Remarks: `inviteFromPage` in `TeamPage.tsx` ignores the return value today, so it still compiles.
- Comments:
- Suggest: Export `InviteResult` from the feature barrel if one is added later.
- Enhancement:
- Follow-up: none

### Phase P2 — Implementation and integration

#### [ ] PL-036 — Add the InviteDialog shell with six states

- Feature: `team-invitations`
- Phase: P2
- Tags: `PL-036`
- Depends on: PL-035
- Paths: `src/features/team/InviteDialog.tsx (new)`
- Scope: all
- Change: Create `InviteDialog` with props `open`, `onOpenChange`, `onInvite(email, role) => Promise<InviteResult>`. Hold a `state` of `idle | validation-error | submitting | success | duplicate | failed`. Validate the email before calling `onInvite`; call it once per submit; keep entered values in `failed`; restore focus to the trigger on close.
- Sample:
  ```tsx
  <InviteDialog open={open} onOpenChange={setOpen} onInvite={(email, role) => invite(email, role)} />
  ```
- Verify: `pnpm test -- InviteDialog` (written in PL-039) passes for every state.
- Remarks: Follow `TeamPage` styling; no new dependencies (scoped AGENTS.md).
- Comments:
- Suggest: Extract the role options into a constant if a second consumer appears.
- Enhancement:
- Follow-up: none

#### [ ] PL-037 — Wire the dialog into TeamPage

- Feature: `team-invitations`
- Phase: P2
- Tags: `PL-037`
- Depends on: PL-036
- Paths: `src/features/team/TeamPage.tsx`
- Scope: all
- Change: Add an **Invite member** button that opens `InviteDialog`; on `status: "sent"` call `listMembers()` again; on `duplicate` do not refresh. Keep the existing exports `TeamPage` and `inviteFromPage` unchanged (PL-000 risk note).
- Sample:
  ```tsx
  <button onClick={() => setOpen(true)}>Invite member</button>
  <InviteDialog open={open} onOpenChange={setOpen} onInvite={invite} />
  ```
- Verify: `pnpm test -- TeamPage` still passes.
- Remarks: `TeamPage.test.tsx` imports `TeamPage`; do not rename it.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: none

#### [ ] PL-038 — Implement the state visuals

- Feature: `team-invitations`
- Phase: P2
- Tags: `PL-038`
- Depends on: PL-036
- Paths: `src/features/team/InviteDialog.tsx`
- Scope: all
- Change: Render the content of the state matrix: inline message for `validation-error`, disabled fields plus spinner label for `submitting`, confirmation text for `success`, "Already invited" notice for `duplicate`, error text plus **Retry** for `failed`. Use `role="alert"` for error and duplicate messages.
- Sample:
  ```tsx
  {state === "failed" && <p role="alert">Could not send the invite. <button onClick={submit}>Retry</button></p>}
  ```
- Verify: `pnpm test -- InviteDialog` asserts the text of each state.
- Remarks: Keep copy short; final wording is a design review item.
- Comments:
- Suggest:
- Enhancement: Add a reduced-motion variant of the spinner later.
- Follow-up: none

### Phase P3 — Verification and tests

#### [ ] PL-039 — Test every dialog state

- Feature: `team-invitations`
- Phase: P3
- Tags: `PL-039`
- Depends on: PL-037, PL-038
- Paths: `src/features/team/InviteDialog.test.tsx (new)`
- Scope: all
- Change: Add one test per state (six), one test that an invalid email never calls `onInvite`, one that `onInvite` is called exactly once on submit, and one that Escape closes the dialog and returns focus to the trigger.
- Sample:
  ```tsx
  test("invalid email does not call onInvite", async () => {
    const onInvite = vi.fn();
    render(<InviteDialog open onOpenChange={() => {}} onInvite={onInvite} />);
    // type "nope", submit, expect(onInvite).not.toHaveBeenCalled()
  });
  ```
- Verify: `pnpm test -- InviteDialog` passes with at least 9 tests.
- Remarks: Mock `onInvite`; do not call the real API.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: PL-044

#### [ ] PL-040 — Test the invite contract

- Feature: `team-invitations`
- Phase: P3
- Tags: `PL-040`
- Depends on: PL-035
- Paths: `src/api/teamApi.ts`
- Scope: all
- Change: Add `src/api/teamApi.test.ts (new)` asserting `invite("a@b.co", "member")` resolves to `{ status: "sent", email: "a@b.co", role: "member" }`.
- Sample:
  ```ts
  expect(await invite("a@b.co", "member")).toEqual({ status: "sent", email: "a@b.co", role: "member" });
  ```
- Verify: `pnpm test -- teamApi` passes.
- Remarks: First test that exercises `invite`; `graphify tests invite` returned none before this task.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: PL-045

### Phase P4 — Documentation refactor and close

#### [ ] PL-041 — Merge the usage guide into team-ui.md

- Feature: `team-invitations`
- Phase: P4
- Tags: `PL-041`
- Depends on: PL-039, PL-040, PL-034
- Paths: `docs/plans/frontend/team-ui.md`
- Scope: all
- Change: Enhance the existing doc in place using the doc template: Overview, usage example for `InviteDialog`, the state matrix, the `InviteResult` contract, reusable prompts, a trace table (PL-035 to PL-040 to code paths), Remarks and Tags. Do not copy `plan.md` verbatim and do not create a second file.
- Sample:
  ```md
  | Tag | Code path | Doc section | Status |
  |---|---|---|---|
  | PL-036 | `src/features/team/InviteDialog.tsx` | Usage guide | documented |
  ```
- Verify: `rg "PL-036" docs/plans/frontend/team-ui.md` finds the trace row.
- Remarks: Cross-link related plans by tag, not by path.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: none

#### [ ] PL-042 — Re-run agent and leaf analysis

- Feature: `team-invitations`
- Phase: P4
- Tags: `PL-042`
- Depends on: PL-041
- Paths: `docs/plans/specs/team-invitations/agent-impact.md`, `docs/plans/specs/team-invitations/followups.md`
- Scope: all
- Change: Re-run the agent and path analysis and update the "After" section of `agent-impact.md`. For leaf tasks PL-039 and PL-040, run `graphify importers`, `graphify tests` and `graphify callers` on the changed symbols (or `rg` when graphify is unavailable) and record follow-ups in `followups.md`.
- Sample: `graphify callers invite --depth 2`
- Verify: `python3 .opencode/skills/spec-plan-docs/scripts/lint_plan.py docs/plans/specs/team-invitations` passes.
- Remarks: Graph results are leads; confirm each follow-up with `rg` before recording it.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: none

#### [ ] PL-043 — Append the learning log

- Feature: `team-invitations`
- Phase: P4
- Tags: `PL-043`
- Depends on: PL-042
- Paths: `docs/plans/specs/_learning-log.md (new)`
- Scope: all
- Change: Append an entry with profile, what worked, what failed, a lesson and a proposed skill patch (not applied).
- Sample:
  ```md
  ## 2026-12-16 — team-invitations
  - Profile: standard
  - Proposed skill patch: none. Not applied.
  ```
- Verify: `rg "team-invitations" docs/plans/specs/_learning-log.md` finds the entry.
- Remarks: Never edit `SKILL.md` automatically.
- Comments:
- Suggest:
- Enhancement:
- Follow-up: none

## 5. Tag map

| Tag | Phase | Task | Status | Docs |
|---|---|---|---|---|
| PL-032 | P0 | Verify agent instruction scope | [ ] | agent-impact.md |
| PL-033 | P0 | Confirm InviteDialog is absent (ADD) | [ ] | analysis.md |
| PL-034 | P0 | Locate the documentation target | [ ] | docs-impact.md |
| PL-035 | P1 | Type the invite result | [ ] | team-ui.md |
| PL-036 | P2 | Add the InviteDialog shell with six states | [ ] | team-ui.md |
| PL-037 | P2 | Wire the dialog into TeamPage | [ ] | team-ui.md |
| PL-038 | P2 | Implement the state visuals | [ ] | team-ui.md |
| PL-039 | P3 | Test every dialog state | [ ] | team-ui.md |
| PL-040 | P3 | Test the invite contract | [ ] | team-ui.md |
| PL-041 | P4 | Merge the usage guide into team-ui.md | [ ] | team-ui.md |
| PL-042 | P4 | Re-run agent and leaf analysis | [ ] | agent-impact.md |
| PL-043 | P4 | Append the learning log | [ ] | _learning-log.md |

## 6. Documentation impact

| Tag | Change | Existing doc | Action | Owner |
|---|---|---|---|---|
| PL-041 | Usage guide, state matrix, contract | `docs/plans/frontend/team-ui.md` | enhance in place | `build` |
| PL-043 | Lessons | `docs/plans/specs/_learning-log.md` | append | `build` |

## 7. Follow-up register

| Follow-up | Source leaf | Why | Related code | Suggested action | Priority |
|---|---|---|---|---|---|
| PL-044 | PL-039 | Tab cycling inside the dialog is untested | `src/features/team/InviteDialog.tsx` | Add a Tab-cycle accessibility test | P2 |
| PL-045 | PL-040 | `listMembers` has no test | `src/api/teamApi.ts` | Add a contract test | P3 |

## 8. Completion gates

- [x] G1 use case approved
- [x] G2 plan self-contained and tags mapped
- [x] G3 agent/path impact complete
- [x] G4 docs impact complete
- [ ] G5 every task verified or blocked
- [ ] G6 docs refactored and old docs enhanced
- [ ] G7 leaf tasks and follow-ups recorded
- [ ] G8 learning log appended
