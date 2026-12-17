# Graphify integration

Graphify turns a folder of code, docs, PDFs and configs into a queryable knowledge graph
(`graphify-out/graph.json`). This skill uses it as an **optional accelerator** for impact analysis.
Every step still works without it (see "Fallback" below), so never block a plan on installing it.

Contents: 1 Facts · 2 Install ladder · 3 Build the graph · 4 What each mode may do ·
5 Step-by-step use · 6 Trust rules · 7 Docs layer · 8 MCP option · 9 Privacy ·
10 Fallback · 11 Troubleshooting · 12 Uninstall

## 1. Facts (verified)

| Item | Value |
|---|---|
| Official repo | https://github.com/Graphify-Labs/graphify (docs: https://docs.graphify.com) |
| PyPI package | `graphifyy` (double **y**). Other `graphify*` packages are not affiliated. The CLI command is `graphify`. |
| Needs | Python 3.11.5–3.14, and `uv` (recommended) or `pipx` |
| Licenses | Apache-2.0 and MIT |
| Verified here | v0.9.130 on Python 3.12: install, `extract --code-only`, `query`, `def`, `callers`, `importers`, `tests`, `affected`, `god-nodes`, `cycles`, `update`, `opencode install`, `graphify-mcp --help` |
| Code parsing | Local tree-sitter AST, no LLM, nothing leaves the machine |
| Edge confidence | `EXTRACTED` (explicit in source) vs `INFERRED` (resolved by Graphify) |
| Graph metadata | `graph.json` stores `built_at_commit`, `graph.graphify_version`, `graph.schema_version` |

Commands change between releases. Run `graphify --help` after installing and prefer it over this file when they disagree.

## 2. Install ladder

Do these in order, stopping at the first rung that is enough. Rungs B–D change files outside `docs/plans/specs/`, so they need approval (see section 4).

**A. CLI (no project files touched)**

```bash
uv tool install graphifyy          # recommended; if 'graphify' is not found: uv tool update-shell
# alternatives: pipx install graphifyy   |   pip install graphifyy
graphify --version
```

Plain `uvx graphify ...` fails because the package is `graphifyy`; use `uvx --from graphifyy graphify ...`.

**B. Register the assistant skill for OpenCode**

```bash
graphify install --platform opencode              # user-global
graphify install --platform opencode --project    # into this repo
```

Observed with `--project`: writes `.opencode/skills/graphify/SKILL.md` and `.graphify_version`, `.opencode/plugins/graphify.js`, and a `## graphify` section in the root `AGENTS.md`. Commit with `git add .opencode/ AGENTS.md`.

**C. Always-on guidance (optional)**

```bash
graphify opencode install
```

Observed: appends about 14 lines under `## graphify` to the root `AGENTS.md` and writes `.opencode/plugins/graphify.js` (a `tool.execute.before` hook). The section tells agents to query the graph before grepping and to run `graphify update .` after code changes.

**D. Git hook and extras (optional)**

```bash
graphify hook install     # rebuild on commit/checkout/merge; after `git pull` run: graphify update .
graphify hook status
uv tool install "graphifyy[pdf,office]"   # PDF and .docx/.xlsx extraction; other extras: mcp, watch, sql, ollama, all
```

Install `ripgrep` (`rg`) as well: `graphify callers` cross-checks its answer with it and reports "rg cross-check skipped" otherwise.

## 3. Build the graph

| Goal | Command | Needs an LLM key? |
|---|---|---|
| Code only, fully offline | `graphify extract . --code-only` | no |
| Code + docs/PDFs/images | `/graphify .` inside the assistant, or `graphify extract .` with a backend configured | yes (semantic pass) |
| Refresh code after edits | `graphify update .` | no |
| Refresh docs after edits | `/graphify docs/plans --update` inside the assistant | yes |
| Cluster again / report | `graphify cluster-only .` | optional (community names) |

Notes:
- `extract --code-only` writes `graph.json` and `.graphify_analysis.json`; run `graphify cluster-only .` to also produce `GRAPH_REPORT.md`.
- `graphify update` says so when doc changes need the assistant's semantic pass; code-only updates are enough for impact analysis.
- Add `graphify-out/` to `.gitignore` unless the team deliberately commits the graph. Put noise in `.graphifyignore`.
- Code-only graphs do not contain `docs/plans/**` content. If you need plan docs in the graph, run the semantic pass (section 7).

## 4. What each mode may do

| Action | PLAN / REFINE / ANALYZE / FOLLOWUP | EXECUTE / DOCUMENT |
|---|---|---|
| Read `graphify-out/` and run `graphify query/path/explain/def/callers/callees/importers/tests/affected/outline/god-nodes/cycles` | yes | yes |
| Build or update the graph (`extract --code-only`, `update .`) | yes: writes only the derived, gitignored `graphify-out/` | yes |
| `uv tool install graphifyy` | ask first | ask first |
| `graphify install ...`, `graphify opencode install`, `graphify hook install` | **no**: they edit `AGENTS.md`, `.opencode/` or `.git/hooks`; propose as a plan task instead | yes, only as an approved task, and update `agent-impact.md` |
| Semantic pass over docs (sends text to a model) | ask first (section 9) | ask first |

Why: PLAN must not change anything the team reviews. `AGENTS.md` and `.opencode/` define agent behaviour and scopes, so installing Graphify is itself a path change that belongs in `agent-impact.md` (new skill ID `graphify`, new plugin, extra root instructions).

## 5. Step-by-step use

Run `python3 scripts/graphify_probe.py` first. Its `engine` says whether to use `graphify`, `update` the graph, `build` one, or fall back to `grep`. Record the engine in `plan.md` Meta and `meta.json`.

| Skill step | Question | Graphify command | Record in |
|---|---|---|---|
| 2 Agent and path impact | Which files import the path I will move or edit? | `graphify importers <file>` | `agent-impact.md` |
| 3 Component FOUND/ADD | Does `<Component>` exist, where, and what does it contain? | `graphify def <Name>`, `graphify outline <file>` | task `Paths`, `analysis.md` |
| 3 Footprint | What breaks if I change this symbol? | `graphify affected "<Name>" --depth 2`, `graphify callers <Name> --depth 2` | `analysis.md` Risks |
| 3 Architecture | What are the hubs and cycles? | `graphify god-nodes --top 10`, `graphify cycles` | `analysis.md` Risks |
| 3 Cross-file flow | How does A reach B? | `graphify path "A" "B"`, `graphify chain A B` | `analysis.md` |
| 5 Phasing | Which files belong together? | communities in `GRAPH_REPORT.md` or `graphify query "<feature>"` | phase map (one phase per community when sensible) |
| 5 Task ordering | What must change first? | `graphify callees <Name>` and `importers` give the dependency direction | `Depends on` |
| 9 Leaf analysis | Who uses the leaf, and what tests it? | `graphify callers`, `graphify importers`, `graphify tests <Name>` | `followups.md` |
| 9 Doc drift | What does the doc say about this symbol? | `graphify section "<heading>"` (after a doc pass) | `docs-impact.md` |

Exit codes for `query`, `path`, `explain`: `0` answer, `3` ambiguous name (candidates listed; rerun with `FILE:NAME` or `Class.method`), `4` no match.

Persist a good answer for next time: `graphify save-result --question Q --answer A --nodes N1 N2 --outcome useful` (writes under `graphify-out/memory/`).

## 6. Trust rules (accuracy)

1. **Leads, not proof.** Before a path or symbol goes into a task, open the file or run `rg`. The skill's rule "never invent a path" still applies.
2. **`INFERRED` edges** are hypotheses. Say "inferred" in `analysis.md` and verify.
3. **Empty is not absent.** Observed: `graphify tests listMembers` printed "no tests found" although a test file existed, because that test file yielded no symbols. Confirm with `rg "<Name>" --glob "*test*"`.
4. **Freshness.** `graphify_probe.py` compares `built_at_commit` with `HEAD`. Uncommitted edits are not in the graph; run `graphify update .` after edits and before the post-implementation re-check.
5. **Ambiguity.** Exit code 3 means do not guess. Qualify the name.
6. **Say which engine produced a claim** when it matters: "(graphify, at HEAD)" or "(rg)".

## 7. Docs layer

Plans and docs are not in a code-only graph. To make `docs/plans/**` queryable, run the semantic pass on that folder (`/graphify docs/plans --update` inside the assistant). Graphify then links `# NOTE:` and `# WHY:` comments and ADR/RFC citations to code, and `graphify section "<heading>"` can print a Markdown section without opening the file. Use it to find existing docs that already discuss a symbol before choosing a merge target; `scripts/discover.py --tags ...` remains the source of truth for placement.

## 8. MCP option

For assistants that should call the graph as tools instead of shelling out:

```bash
uv tool install "graphifyy[mcp]"
graphify-mcp --graph graphify-out/graph.json        # stdio by default
```

OpenCode local-server shape for `opencode.json` (check your OpenCode version's schema):

```jsonc
{ "mcp": { "graphify": { "type": "local", "command": ["graphify-mcp", "--graph", "graphify-out/graph.json"], "enabled": true } } }
```

Tools exposed by Graphify's MCP server include `query_graph`, `affected`, `shortest_path`, `get_node`, `get_neighbors`, `get_community`, `god_nodes`, `get_section` and `graph_stats`. Pick **one** query path (CLI skill or MCP) as primary; do not paste two unconditional instruction blocks into `AGENTS.md`. Editing `opencode.json` is a config change: record it in `agent-impact.md`.

## 9. Privacy

| Input | Where it is processed |
|---|---|
| Code | locally, tree-sitter; nothing leaves the machine |
| Video/audio | locally (faster-whisper) |
| Docs, PDFs, images | sent to the model behind the assistant, or to the configured backend for the semantic pass |

For confidential plans use `--code-only`, `GRAPHIFY_BACKEND=none`, or a local backend (`--backend ollama`). Every `query`, `path`, `explain` is logged to `~/.cache/graphify-queries.log` (timestamp, question, node count); disable with `GRAPHIFY_QUERY_LOG_DISABLE=1`. Graphify states it has no telemetry.

## 10. Fallback (no Graphify)

```bash
# definition of X
rg -n -e "(function|class|const|def|fn|interface|type) X\b"
# callers and importers of X (exclude vendored code)
rg -n "\bX\(" -g '!node_modules'
rg -n "from .*<module>"
# tests that mention X
rg -l "\bX\b" -g "*test*" -g "*spec*"
# history and uncommitted changes for a path
git log --oneline -- <path>
git status --short && git diff -- <path>
# symbols in one file
rg -n "^(export )?(async )?(function|class|const)" <file>
```

State `engine: grep` in Meta and widen the manual review of leaf tasks, since text search misses dynamic and indirect calls. If `rg` is missing use `grep -rn`.

## 11. Troubleshooting

| Symptom | Fix |
|---|---|
| `graphify: command not found` | `uv tool update-shell`, restart the shell; tool bin dir is usually `~/.local/bin` |
| `ModuleNotFoundError: No module named 'graphify'` | the skill's recorded Python (`graphify-out/.graphify_python`) differs from the one pip used; reinstall with `uv tool install` or `pipx` |
| `No solution found ... graphify` with `uvx` | use `uvx --from graphifyy graphify ...` |
| `rg cross-check skipped` | install ripgrep |
| Graph looks populated but symbols are missing | ambiguous extension (`.inc`, `.h`, `.m`); set `language.<ext>=<lang>` in `.graphifyrc` |
| Query says ambiguous (exit 3) | use `FILE:NAME` or `Class.method` |
| PowerShell | run `graphify .` not `/graphify .` |
| Codex | invoke as `$graphify`, not `/graphify` |

## 12. Uninstall

```bash
graphify uninstall            # removes Graphify from all detected platforms
graphify uninstall --purge    # also deletes graphify-out/
graphify opencode uninstall   # only the AGENTS.md section and .opencode/plugins/graphify.js
graphify hook uninstall
```

Removing the `AGENTS.md` section and the plugin is again a path change: update `agent-impact.md`.
