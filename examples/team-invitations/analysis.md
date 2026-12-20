# Analysis — Team Invitations

## Footprint

| Area | Detail | Evidence / Verified how |
|------|--------|------------------------|
| Spec dir | `examples/team-invitations/` | this directory |
| Backend | `backend/apps/invitations/` (new) | plan PL-002 |
| Frontend | `frontend/src/components/InviteButton.astro` (new) | plan PL-003 |
| Agent scope | root `AGENTS.md` product table | plan PL-004 |
| Docs | `docs/guides/invitations.md`, `docs/documentation/invitations.md` (new) | plan PL-001, PL-005 |

## Constraints

| Constraint | Detail | Source |
|------------|--------|--------|
| Tags append-only, unique | PL-### never reused within a spec | references/progress-tracking.md |
| PLAN mode must not edit source code | spec files only | SKILL.md |
| No graphify; skill-discovery + rg/git | engine = skill-discovery | references/skill-discovery.md |

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Token leakage via email forward | Medium | High | short expiry, single-use tokens |
| Duplicate invitations | High | Low | unique constraint + reuse pending token |
| Stale docs after rename | Medium | Medium | docs-impact trace table |

## Decisions

| Decision | Rationale | Evidence |
|----------|-----------|----------|
| Tokens stored hashed | limits leakage impact | security review convention |
| 7-day expiry | balance usability vs risk | product decision |

## Open Questions

- None for the sample; real work would list them here.
