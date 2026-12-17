# Project analysis playbook

Use in **ANALYZE** mode, or as Step 3 of PLAN. Output: `analysis.md` in the spec folder. The goal is
a short, verified picture of what the feature touches, so the plan's tasks are accurate on the first draft.

Contents: 1 Method · 2 Checklist · 3 analysis.md template · 4 Depth by profile · 5 Common pitfalls

## 1. Method

1. **Frame.** Restate the feature in one sentence and list the nouns (components, endpoints, tables, commands). These are the search seeds.
2. **Pick the engine.** `python3 scripts/graphify_probe.py`. Use Graphify when it says `graphify`; otherwise `rg`/`git`. Write the engine in `analysis.md`.
3. **Inventory.** Run `python3 scripts/discover.py`: docs root, categories, tags, all nested `AGENTS.md`, agents with permissions, `opencode.json` keys, verification commands.
4. **Trace the footprint.** For each seed: definition, callers, importers, tests, docs mentioning it. Graphify: `def`, `callers`, `importers`, `tests`, `affected`. Grep: see `graphify-integration.md` section 10.
5. **Measure risk.** Hubs (`god-nodes`), cycles (`cycles`), files with no tests, files in several `AGENTS.md` scopes, public exports that other packages import.
6. **Verify.** Every row in `analysis.md` carries a "Verified how" cell. Graph output alone is not verification.
7. **Decide.** Turn findings into decisions with reasons (PL-000 remarks) and into candidate phases and tasks.

## 2. Checklist

- [ ] Seeds listed; each classified `FOUND` (with path) or `ADD`.
- [ ] Callers, importers and tests found for every symbol that will change.
- [ ] All nested `AGENTS.md` that govern touched paths read; constraints copied into tasks.
- [ ] Agent IDs and `edit` permissions listed; advisory-only agents marked.
- [ ] Existing docs that cover the topic found (merge target chosen).
- [ ] Verification commands found in the repo, not invented.
- [ ] Hubs, cycles and untested files recorded as risks with a mitigation.
- [ ] Unknowns listed as questions, not guessed.

## 3. analysis.md template

```markdown
# Project analysis: <feature-slug>

Engine: `graphify` | `grep` (<why>). Graph at HEAD: yes | no | n/a.
Rule: every row was opened or `rg`-checked; graph output is a lead, not proof.

## Footprint

| Area | Evidence (file:line or symbol) | Verified how |
|---|---|---|
| API | `src/api/x.ts:12` `fn` | `graphify def fn` then opened file |
| Callers | `src/ui/Y.tsx:40` | `graphify callers fn`, `rg "fn\("` |
| Importers | `<file>` | `graphify importers <file>` |
| Tests | `<test file>` or "none" | `graphify tests fn` and `rg` |
| Docs | `docs/plans/<dir>/<doc>.md` | `discover.py --tags ...` |

## Constraints from AGENTS.md

| Scope file | Rule that affects this feature |
|---|---|

## Risks

| # | Risk | Evidence | Mitigation (task tag) |
|---|---|---|---|

## Decisions

| Decision | Choice | Why |
|---|---|---|

## Open questions

- <question and who can answer>
```

## 4. Depth by profile

| Profile | Analysis depth |
|---|---|
| `quick` | seeds, callers, tests; skip hubs and cycles |
| `standard` | full checklist above |
| `deep` | add `graphify path` between the feature's layers, reverse `affected --depth 3`, history (`git log`) of the hottest files, and an edge-case and accessibility list |
| `custom` | the user's required sections plus the standard checklist |

## 5. Common pitfalls

- Trusting a graph that is older than `HEAD` (run `graphify update .`).
- Treating "no tests found" as "untested" without an `rg` check.
- Reading only the root `AGENTS.md`; nested ones override it for their directory.
- Planning to edit a file that an earlier task creates: mark the creator `(new)` and let later tasks reference the same path.
- Writing "see analysis.md" inside a task. Copy the finding into the task (No-reference rule).
