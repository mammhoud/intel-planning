# Project analysis: team-invitations

Engine: `graphify` (graph matches HEAD; verified with `scripts/graphify_probe.py`).
Every row below was confirmed by opening the file or running `rg`; graph output is a lead, not proof.

## Footprint

| Area | Evidence | Verified how |
|---|---|---|
| API | `invite` is defined at `src/api/teamApi.ts:3` | `graphify def invite`, then read the file |
| Caller | `inviteFromPage` calls `invite` at `src/features/team/TeamPage.tsx:3` | `graphify callers invite`, then `rg "invite\(" src` |
| Importers | `src/api/teamApi.ts` is imported only by `TeamPage.tsx` | `graphify importers src/api/teamApi.ts` |
| Tests | `TeamPage.test.tsx` imports `TeamPage`; no test touches `invite` | `graphify tests invite` returned none; `rg "invite" --glob "*.test.*"` confirmed |
| Hubs | `invite()` and `listMembers()` are the most connected nodes | `graphify god-nodes --top 3` |
| Cycles | none | `graphify cycles` |

## Risks

1. Changing the return type of `invite` breaks `inviteFromPage` unless it is updated in the same change (PL-035, PL-037).
2. No existing test covers `invite`; PL-040 adds the first one.
3. `src/features/team/AGENTS.md` forbids new dependencies, so a dialog library is not an option.

## Decisions

| Decision | Choice | Why |
|---|---|---|
| Dialog implementation | Hand-built using existing styles | AGENTS.md scope forbids new dependencies |
| Result shape | Discriminated `status` field | Lets the UI branch without parsing error strings |
