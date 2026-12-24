# Follow-ups: team-invitations

| Follow-up | Source leaf | Why | Related code | Suggested action | Priority |
|---|---|---|---|---|---|
| PL-044 | PL-039 | Dialog focus trap is asserted only for Escape, not Tab cycling | `src/features/team/InviteDialog.tsx` | Add a Tab-cycle accessibility test | P2 |
| PL-045 | PL-040 | `listMembers` has no test; `graphify tests listMembers` returned none | `src/api/teamApi.ts` | Add a contract test for `listMembers` | P3 |
