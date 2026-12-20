# Progress Tracking Reference

Maintaining `progress.md` (Step 5 / Step 8).

## progress.md Format

```markdown
# Progress — <feature-slug>

> Tracks Added / Not Added per PL-### tag. Updated at the end of every EXECUTE task.

| Tag | Status | Added | Not Added | Evidence | Last Verified |
|-----|--------|-------|-----------|----------|---------------|
| PL-001 | in-progress | `backend/urls.py` route added | `frontend/src/pages/` route | `rg "^path.*urls" backend/urls.py` | 2026-12-20 |
| PL-002 | not-started | — | `models.py` new field | — | — |
| PL-003 | done | `serializers.py` | — | `rg "class.*Serializer" serializers.py` | 2026-12-20 |
```

## Column Definitions

| Column | Meaning |
|--------|---------|
| Tag | The PL-### tag (from plan.md) |
| Status | `not-started` \| `in-progress` \| `done` \| `blocked` |
| Added | Files/symbols confirmed present in the tree (verified via `rg` / `git`) |
| Not Added | Files/symbols required by the plan but not yet present |
| Evidence | The `rg`/`git` command that confirms Added status |
| Last Verified | Date the row was last confirmed |

## Rules

- `progress.md` is **mandatory** for every spec.
- Update `progress.md` at the end of every `EXECUTE` task.
- Review `progress.md` at every gate (G5, G6).
- `lint_plan.py` checks that every PL-### tag has a row in `progress.md`.
- "Added" must be provable — never claim a file exists without `rg` confirmation.