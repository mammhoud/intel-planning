# Dynamic discovery

Never hardcode team, edition or category directories. Discover them each run. Run
`python3 scripts/discover.py` (add `--json` for machines); the manual equivalents are below for
environments without Python.

Contents: 1 Config · 2 Frontmatter schema · 3 Classification · 4 Placement algorithm ·
5 Tag allocation · 6 Manual equivalents

## 1. Config

Optional file `.spec-plan.json` at the repo root (or `docs/plans/specs/.spec-plan.json`).
Absent means defaults. Copy `assets/spec-plan.config.example.json` to start.

| Key | Default | Meaning |
|---|---|---|
| `docs_root` | auto: first existing of `docs/plans`, `docs/plan`, `docs/specs`, `docs` | where plans live |
| `specs_dir` | `specs` | spec folders live in `<docs_root>/<specs_dir>/<feature>/` |
| `tag_prefix` | `PL` | tag prefix; `PL` gives `PL-001` |
| `reserved_tags` | `{}` | tags that are canonical decisions and must never be reused, e.g. `{"PL-019": "edition matrix"}` |
| `plan_exclude_dirs` | `specs`, `archive`, `planinc`, `workspace-*`, `by-*` | skipped when classifying plan docs |
| `analysis_engine` | `auto` | `auto` (probe), `graphify`, or `grep` |

## 2. Frontmatter schema for plan docs

```yaml
---
category: backend        # one of: backend frontend design testing data release planning architecture decision
team: platform           # optional, free text
edition: main            # optional: solo | main | cloud | all (or your own editions)
status: active           # optional: draft | active | done | archived
---
```

Only top-level `key: value` pairs are read. Docs without `category:` still work; they are classified by directory name, and DOCUMENT mode adds `category:` when it enhances them.

## 3. Classification

Decide a directory's role from evidence, in this order:

| Evidence | Role |
|---|---|
| contains files named `PL-###-*.md` or a `decision` category | `decision` records (canonical, never reuse their tags) |
| has an `active/` subfolder | in-flight work |
| `category:` frontmatter of the files inside | that category (majority wins) |
| directory name equals a known edition (`solo`, `main`, `cloud`, or any `edition:` value in use) | edition-specific plans |
| directory name equals a category word | that category |

Category to feature area: sync, API, data model, CSV -> `backend`; UI, components, responsive -> `frontend` or `design`; tests, analytics, delivery status -> `testing`; metrics, reports -> `data`; marketplace, release readiness -> `release`; roadmap, architecture -> `planning` or `architecture`.

## 4. Placement algorithm

1. Collect related tags: tags the feature touches plus tags found by `tags.py used` near the topic.
2. `discover.py --area <area> --tags <PL-a,PL-b> [--edition <e>]` scores each directory:
   `3 x tag matches + 2 x category match + 1 x directory name matches area + 1 x name matches edition`.
3. Highest score wins; ties go to the directory with more files of that category.
4. No score: create `<feature-slug>.md` in the closest category directory (create the directory only if no category directory exists).
5. If the winning directory already has a doc on the topic, **merge into it**; do not create a duplicate.
6. Cross-link related plans by `PL-###` tag, never by moving files or by absolute paths.
7. Record the choice and the evidence in `docs-impact.md`.

## 5. Tag allocation

`python3 scripts/tags.py next -n <count>` returns unused tags: above every tag found in `docs_root`, never `PL-000`, never reserved. Allocate all the tags a plan needs in one call, then assign them in order. Follow-ups get tags from the same call (ask for a few extra) or a later call; completed tags are never reused.

## 6. Manual equivalents

```bash
find docs/plans -maxdepth 2 -type d -not -path "docs/plans/specs*"            # directories
grep -rhoE "^category: *[a-z]+" docs/plans --include="*.md" | sort | uniq -c   # categories
grep -rhoE "PL-[0-9]{3,}" docs/plans --include="*.md" | sort -u | tail -1      # highest tag
find . -name AGENTS.md -not -path "*/node_modules/*" -not -path "./.git/*"     # all nested AGENTS.md
find .opencode/agents -name "*.md"                                             # agent IDs = path under agents/ without .md
```
