# Discovery Reference

Placing docs, classifying directories, allocating tags, working without Python.

## Docs Placement Algorithm (`scripts/discover.py --area <area> --tags <PL-a,PL-b>`)

1. Determine the area from the task's `Scope`/`Change` (docs, backend, frontend, devops, design, planning, testing).
2. Map area to docs subdirectory:
   - docs → docs/documentation/
   - backend → docs/backend/
   - frontend → docs/frontend/
   - devops → docs/devops/
   - design → docs/design/
   - planning → docs/planning/
   - testing → docs/testing/
3. Find the existing doc that best matches the topic (via `rg` search for keywords).
4. If found: enhance in place. If not found: create canonical page following `references/doc-template.md`.
5. Record the action in `docs-impact.md` trace table.

## Directory Classification (per DOC-GROUPING.md)

| Category Group | Source Directories | Target Directory |
|---|---|---|
| architecture | architecture, features, decisions | docs/architecture/ |
| backend | backend, libs, plugins | docs/backend/ |
| frontend | frontend | docs/frontend/ |
| devops | devops, publish, scripts, dev | docs/devops/ |
| data | data | docs/data/ |
| design | design, assets, src, public | docs/design/ |
| testing | testing, tests, audit | docs/testing/ |
| documentation | documentation, guides, operations, changelogs, ... | docs/documentation/ |
| planning | planning, plans, agenda, startup | docs/planning/ |

## Tag Allocation (without Python)

1. Read existing `PL-###` tags from all `.md` files in the spec dir (`rg "PL-\d{3}"`).
2. Find the highest number N used.
3. Allocate PL-(N+1), PL-(N+2), ... for new tasks.
4. Never reuse a tag; never use PL-000 for a task.
5. Record allocations in `plan.md` tag map.

## Working Without Python

If Python is unavailable, use manual equivalents:
- `rg "PL-\d{3}"` instead of `scripts/tags.py used`
- `rg <pattern>` instead of `scripts/discover.py` searches
- Create `meta.json`, `progress.md`, `skills-used.md` by hand following the templates