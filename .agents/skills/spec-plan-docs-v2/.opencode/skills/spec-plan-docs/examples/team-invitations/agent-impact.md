# Agent and path impact: team-invitations

## Before

| Item | Path | Detail |
|---|---|---|
| Root instructions | `AGENTS.md` | Use pnpm; run `pnpm test` before finishing |
| Scoped instructions | `src/features/team/AGENTS.md` | Follow TeamPage styling; no new dependencies |
| Agent `team/reviewer` | `.opencode/agents/team/reviewer.md` | mode `subagent`, `edit: deny` (advisory only) |
| Config | `opencode.json` | `instructions` globs: `AGENTS.md`, `src/**/AGENTS.md`; `default_agent: build` |

## Planned path changes

| Path | Action | Agent ID changes? | AGENTS.md scope changes? | Config update? |
|---|---|---|---|---|
| `src/features/team/InviteDialog.tsx` | add | no | enters `src/features/team/AGENTS.md` scope (intended) | none, glob already covers it |
| `src/features/team/InviteDialog.test.tsx` | add | no | same scope | none |
| `src/api/teamApi.ts` | edit | no | root scope only | none |

## After (re-check at close: PL-042)

- No agent file added, moved or deleted, so no agent ID changes.
- `opencode.json` globs still match every touched path.
- Prompts in `prompts/` must target a build-capable agent: `team/reviewer` is `edit: deny` and is advisory only.
