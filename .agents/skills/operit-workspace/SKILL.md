---
name: operit-workspace
description: "Operit workspace path resolver — the shared, machine-checked source of truth for where code lives in this monorepo. Use BEFORE writing any file path in an Operit skill, doc, or command: it resolves `django-fusion`, `docs/`, product frontends, and CRM/POS trees regardless of whether products sit at the repo root or under `projects/`. Trigger whenever a path is about to be written down, whenever a directory may have been renamed, and when `operit-backend`, `operit-docs`, `operit-doc-authoring`, or `operit-industrial-ui` reference a location. Also use it to explain why a documented path no longer exists."
tags: [paths, workspace, monorepo, resolver, django-fusion, operit]
argument-hint: "<entity name or 'check'>"
---

# Operit Workspace — Resolve Paths, Never Hardcode Them

## 1. Why this skill exists

This workspace has been reorganised repeatedly, and its layout is unusual: the
directory the skills live in is a *partial* checkout, while a second, fuller
checkout of the same workspace is nested under `projects/`. That means a path
remembered from one tree is silently wrong in the other — a skill that says "edit
the framework library under `libs/`" reads perfectly well while the real
directory is one tree over.

So paths are resolved, not asserted. One table (`scripts/workspace_paths.py`) is
the only place paths are written; everything else consults it.

```bash
# What is the real path of an entity right now?
python3 .agents/skills/operit-workspace/scripts/workspace_paths.py resolve django-fusion

# Machine-readable, for piping into other commands
python3 .agents/skills/operit-workspace/scripts/workspace_paths.py resolve --json

# Do any skills/docs point at something that no longer exists?
python3 .agents/skills/operit-workspace/scripts/workspace_paths.py check
```

`check` is the important one. It reads the Operit skill markdown files, extracts
each claim that looks like `SomeDir/some/file.ext`, and verifies it against the
checkout. A rename that breaks a skill shows up as `[STALE]` with the offending
path and file — instead of surfacing only when someone follows the bad advice.

## 2. Using it while working

When you are about to write a path into code, a doc, or a command:

1. Name the **entity**, not the directory — "the django-fusion package",
   "CTC's design tokens", "the docs site".
2. Resolve it: `… workspace_paths.py resolve <entity>`.
3. Write the resolved value into your command or snippet.

If `resolve` prints `(unresolved)`, that is information, not a blocker: the tree
has moved and the entity table is stale. Run `check` to see what else drifted,
then update the table (§4).

Table of the current entities: [`references/path-map.md`](references/path-map.md)
(generated — read it, never edit it).

## 3. Rules

- **Never write a literal product/library path into a skill from memory.** Resolve
  it, then write what you got. Memory is the thing that goes stale.
- **Prefer an entity name over a path in prose.** "Resolve `django-fusion-agents`
  and read it" survives the rename; "read the framework library's agent guide"
  does not.
- **`candidates` order is canonical-first.** The first existing entry is the
  answer; later ones are compatibility aliases that still resolve today.
- **A missing entity is a signal to fix the map, not to guess.**
- **`rg` is not installed here.** Use `grep -r` (or `find | xargs grep`) for
  codebase search; do not write `rg` into a command without a fallback.
- **There is no root `Makefile` in the working root** — the command layer is
  `Justfile` delegating to `Makefile.deploy`, plus each product's own `Makefile`.
  Do not tell anyone to run `make check` at the root.
- **The nested checkout is not a duplicate to clean up.** It is a second, fuller
  checkout of the same workspace; deleting it would remove products the outer
  root does not have.

## 4. After a directory is renamed

This is the maintenance contract that keeps the skills honest:

```bash
# 1. Edit ENTITIES in the script: new path first, old path as fallback.
# 2. Refresh the generated map:
python3 .agents/skills/operit-workspace/scripts/workspace_paths.py emit-reference
# 3. Find every skill still pointing at the old location, and fix the literal:
python3 .agents/skills/operit-workspace/scripts/workspace_paths.py check
```

`check` exits non-zero when anything is stale, so it can gate a PR or a release
step. Add it to CI if you want the breakage caught before a human follows it.

## 5. Adding a new entity

Append to `ENTITIES` with a `purpose`, and order `candidates` canonical-first.
Then re-run `emit-reference`. If the new path is one that several skills will
reference, it belongs here; if it is meaningful to exactly one skill and never
moves, that skill can hold it inline.

## 6. Companion skills

`operit-backend`, `operit-docs`, `operit-doc-authoring`, and
`operit-industrial-ui` all resolve their paths through this skill. If you change
a path those skills rely on, this is where the fix starts.