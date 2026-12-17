# spec-plan-docs

An agent skill that runs a Kiro-style loop for code projects:

**use case -> analysis -> plan -> execute -> docs -> follow-ups -> learning log**

It produces `PL-###`-tagged, self-contained, lint-checked plans, merges the result into your existing project docs,
and (optionally) uses [Graphify](https://github.com/Graphify-Labs/graphify) to analyze impact.

## What you get

| Artifact | Purpose |
|---|---|
| `usecase.md` | actors, flows, design state matrix, EARS acceptance criteria |
| `analysis.md` | verified footprint, constraints, risks, decisions |
| `plan.md` | phases and tagged tasks, each with path, sample, verify |
| `agent-impact.md`, `docs-impact.md` | what changes for agents, and where docs go |
| `followups.md`, `prompts/PL-###.md` | follow-up register, paste-able component prompts |
| `meta.json` | spec state, gates, tag range |

## Install

Copy the skill folder into your repository:

```bash
cp -r .opencode/skills/spec-plan-docs  <your-repo>/.opencode/skills/
```

For other hosts that read the Agent Skills layout, place the same folder under that host's skills directory
(for example `.claude/skills/` or `.agents/skills/`). Requirements: Python 3.8+ for the helper scripts (standard library only).
The skill degrades gracefully without Python (manual commands are in `references/discovery.md`).

Optional configuration: copy `assets/spec-plan.config.example.json` to `.spec-plan.json` at the repo root and set your reserved tags.

### Optional: Graphify

```bash
uv tool install graphifyy                 # the package name has two y's
graphify extract . --code-only            # offline code graph into graphify-out/ (add it to .gitignore)
python3 .opencode/skills/spec-plan-docs/scripts/graphify_probe.py
```

`graphify install --platform opencode --project` and `graphify opencode install` also edit `AGENTS.md` and `.opencode/`;
the skill treats those as approved tasks, not side effects. Details: `references/graphify-integration.md`.

## Use

```text
Use spec-plan-docs to PLAN feature=team-invitations name="Team invitations".
spec-plan-docs REFINE feature=team-invitations      # enhance and re-lint an existing plan
spec-plan-docs EXECUTE feature=team-invitations tag=PL-036
spec-plan-docs DOCUMENT feature=team-invitations
```

Modes: `ANALYZE`, `PLAN`, `REFINE`, `EXECUTE`, `DOCUMENT`, `FOLLOWUP`, `AUTO`. Start with the worked example in
`examples/team-invitations/`.

## Scripts

| Script | What it does | Writes files? |
|---|---|---|
| `scripts/discover.py [--json] [--area A --tags T --edition E]` | docs root, categories, tags, all `AGENTS.md`, agents, config, verify commands, doc placement | no |
| `scripts/tags.py next -n N` / `used` | collision-free tag allocation | no |
| `scripts/lint_plan.py <spec-dir> [--no-paths]` | rubric and tag checks, leaf-task list; exit 1 on error | no |
| `scripts/graphify_probe.py` | use Graphify, update/build the graph, or fall back to text search | no |

## Verification performed for this release

- Linter: the example passes; seeded defects (undefined dependency, missing path, non-concrete verify, "see above", reserved tag, tag mismatch) are all reported.
- Discovery and tag allocation: run against a mock repository with nested `AGENTS.md`, an agent with `edit: deny`, `opencode.json`, and categorized docs.
- Graphify 0.9.130: `extract --code-only`, `def`, `callers`, `importers`, `tests`, `affected`, `god-nodes`, `cycles`, `update`, `opencode install` (observed file changes) and `graphify-mcp --help`.

Not verified here: the semantic (LLM) pass over docs, `graphify hook install`, and behaviour on Windows.

## Publishing checklist

- [ ] Replace the copyright holder in `LICENSE`.
- [ ] Run `python3 scripts/lint_plan.py examples/team-invitations --no-paths` in CI.
- [ ] Re-check `references/graphify-integration.md` against `graphify --help` for the current Graphify release.
- [ ] Bump `metadata.version` in `SKILL.md` and add a `CHANGELOG.md` entry.

## License

MIT. Graphify is a separate project (Apache-2.0 and MIT) and is not bundled.
