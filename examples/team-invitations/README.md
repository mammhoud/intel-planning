# Example Spec — team-invitations

A complete, lint-clean sample spec for intel-planning. All artifact files are
materialized next to this README — run the linter to verify:

```bash
python scripts/lint_plan.py examples/team-invitations
```

## Files

| File | Purpose |
|------|---------|
| `meta.json` | State (approved), gates G1-G4 true, tags PL-001..PL-006 |
| `usecase.md` | Actors, goal, EARS criteria, interaction state matrix |
| `analysis.md` | Footprint, constraints, risks, decisions |
| `plan.md` | 5 phases, 6 self-contained PL-### tasks |
| `progress.md` | Added/Not Added table per PL-### tag |
| `skills-used.md` | Illustrative installed-skill evaluation; not a live environment scan |
| `agent-impact.md` | Before/After AGENTS.md scopes |
| `docs-impact.md` | Doc trace table |
| `requirement-coverage.md` | Requirement-to-acceptance-to-code/test evidence matrix |\n| `followups.md` | Leaf-task follow-up register (FU-1, FU-2) |
| `prompts/` | Component hand-off prompts |
| `_learning-log.md` | Learning log entry |

## Snapshot

- **Feature:** team-invitations
- **State:** approved (G1-G4 passed, G5-G10 pending execution)
- **Engine:** skill-discovery
- **Tags:** PL-001 .. PL-006
- **Skill rows:** illustrative fixture values; verify actual installed skills in the target environment

## Plan summary

| Phase | Purpose | Tags |
|-------|---------|------|
| P0 | Research, agent impact and path guards | PL-001 |
| P1 | Core contract or data change | PL-002, PL-003 |
| P2 | Implementation and integration | PL-004 |
| P3 | Verification and tests | PL-005 |
| P4 | Documentation refactor and close | PL-006 |

Use this directory as the reference shape when scaffolding a new spec
(`intel-planning init <slug>` copies `spec-template/`).
