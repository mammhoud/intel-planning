# Analysis — <Feature Name>

## Footprint

| Area | Detail | Evidence / Verified how |
|------|--------|------------------------|
| Spec dir | `docs/plans/specs/<slug>/` | `scripts/tags.py used` |
| Docs root | `docs/plans/` | `scripts/discover.py` |
| AGENTS.md files | Root + nested | `scripts/discover.py` |
| Installed skills | `~/.agents/skills/` | `scripts/discover.py` |

## Constraints

| Constraint | Detail | Source |
|------------|--------|--------|
| PLAN mode must not edit source code | Spec files only | spec-plan-docs SKILL.md |
| Tags append-only, unique | PL-### never reused | spec-plan-docs SKILL.md |
| No graphify; skill-discovery + rg/git | Engine = skill-discovery | spec-plan-docs SKILL.md |

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Broken cross-references after moves | High | High | Update all in-doc links |
| Deleting unique content | Medium | High | Check each file before deletion |
| Stale references | Medium | Medium | Run rg for old paths |

## Decisions

| Decision | Rationale | Evidence |
|----------|-----------|----------|
| Engine: skill-discovery | No graphify install needed | spec-plan-docs SKILL.md |
| Tags: PL-### via tags.py | Append-only, unique | scripts/tags.py |

## Open Questions

- List any unresolved items before execution.
