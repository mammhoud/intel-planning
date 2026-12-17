---
name: spec-plan-docs
description: >
  Kiro-style use case -> plan -> execute -> docs loop for code projects. Use whenever the
  user wants to plan a feature or project, write a use case with EARS acceptance criteria and
  a design state, break work into phases and PL-tagged tasks, analyze a codebase, AGENTS.md
  files and agent paths before changing them, generate component hand-off prompts, refactor a
  finished plan into project documentation, record follow-ups, or enhance, complete or publish
  an existing plan. Also use to decide where a new doc belongs under docs/plans, or to map a
  project with Graphify (knowledge graph) before planning. Discovers the project layout at
  runtime, optionally uses Graphify for impact analysis, and lints the plan before approval.
license: MIT
compatibility: >
  Written for opencode (.opencode/skills). The Agent Skills layout also loads in other hosts
  that read SKILL.md. Helper scripts need Python 3.8+ (standard library only). Graphify is
  optional: Python 3.11.5-3.14 and the PyPI package graphifyy.
metadata:
  category: planning
  tags: "spec, plan, docs, agents, follow-ups, PL-tags, component-prompts, graphify, design-state"
  version: "2.0.0"
---

# Spec Plan -> Docs Loop

## Purpose

Turn a feature request into verified, executable artifacts and then into project documentation:

1. A **use case** with a design section (interaction states) and EARS acceptance criteria.
2. A **project analysis**: footprint, risks, constraints, decisions, with evidence for each row.
3. An **agent and path impact analysis** that reads ALL nested `AGENTS.md`.
4. A **plan** of phases and `PL-###`-tagged tasks, each self-contained and linted.
5. **Component prompts** that can be pasted into an agent as a short message.
6. A finished implementation (only after approval).
7. **Project docs refactored from the plan**, merged into existing docs under the docs root.
8. **Leaf-task and related-code analysis** that yields follow-ups.
9. A **learning log** entry, so the skill improves with each use.

Why the structure matters: agents fail on plans that are vague, stale, or invented. Every rule below
exists to make the plan checkable, so a reviewer (or `scripts/lint_plan.py`) can verify it instead of trusting it.

## Quick start

```bash
python3 .opencode/skills/spec-plan-docs/scripts/discover.py          # what does this project look like?
python3 .opencode/skills/spec-plan-docs/scripts/graphify_probe.py    # can I use Graphify, or fall back to rg?
python3 .opencode/skills/spec-plan-docs/scripts/tags.py next -n 12   # collision-free tags for the plan
python3 .opencode/skills/spec-plan-docs/scripts/lint_plan.py docs/plans/specs/<slug>   # before asking for approval
```

Scripts are read-only except where stated, use only the standard library, and are optional helpers:
if Python is unavailable, use the manual equivalents in `references/discovery.md` section 6.
Paths in this file are relative to this skill's directory unless they start with `docs/` or `src/`.

## Project conventions (configurable, discovered)

Nothing project-specific is hardcoded. Defaults come from `scripts/_common.py`; override with an optional
`.spec-plan.json` (see `assets/spec-plan.config.example.json`):

| Convention | Default | Override key |
|---|---|---|
| Docs root | first existing of `docs/plans`, `docs/plan`, `docs/specs`, `docs` | `docs_root` |
| Spec root | `<docs_root>/specs/<feature-slug>/` | `specs_dir` |
| Final docs | enhance files under the docs root (merge, never duplicate) | - |
| AGENTS.md scope | every `AGENTS.md` / `CLAUDE.md` in the repo, nested ones included | - |
| Reserved tags | none | `reserved_tags` (canonical decisions such as an edition matrix) |
| Team, category, edition dirs | discovered from `category:` frontmatter and directory names | `plan_exclude_dirs` |
| Analysis engine | `auto`: Graphify when fresh, otherwise `rg`/`git` | `analysis_engine` |

Reserved tags are canonical decisions. Cite them, never reuse or redefine them.

## Non-negotiables

- **PLAN mode must not edit source code.** It writes only spec files (and the derived, gitignored `graphify-out/` cache). Installing tools or editing `AGENTS.md`, `.opencode/` or `opencode.json` changes agent behaviour and needs approval: propose it as a task.
- **Every task is self-contained.** Repeat the requirement, paths, sample change and verification inside the task. Never write "see design.md" or "see above". The `PL-###` tag is the only allowed shorthand. Why: the task may be handed to an agent that sees nothing else.
- **Verify paths before writing them.** Open the file, search the symbol, check `git status`. A path that will be created is marked `(new)`. Never invent a path.
- **Graph and search output are leads, not proof.** Confirm with the file itself before it enters a task.
- **Tags are append-only and unique.** Allocate with `scripts/tags.py`; never reuse a tag for a different task.
- **Approval gates are mandatory.** No code changes until the plan is approved.
- **Do not auto-edit this skill.** Propose skill patches; apply them only with approval.

## Modes

| Mode | Writes allowed | Stops after |
|---|---|---|
| `ANALYZE` | `analysis.md`, `agent-impact.md`, `docs-impact.md` | Analysis is accepted |
| `PLAN` | `usecase.md`, `analysis.md`, `plan.md`, impact files, prompt files, `meta.json` | Plan is approved |
| `REFINE` | `plan.md` only (and `meta.json` state) | Updated plan is approved |
| `EXECUTE` | Source code and `plan.md` status | All tags done or blocked |
| `DOCUMENT` | Project docs under the docs root, agent docs, learning log | Documentation is accepted |
| `FOLLOWUP` | `followups.md` only | Follow-ups are recorded |
| `AUTO` | All of the above, behind gates | Docs and follow-ups complete |

If the mode is unclear, use `PLAN`. If the request is to "enhance", "complete" or "publish" an existing plan, use `REFINE` (plan) or `DOCUMENT` (docs) and start by linting what exists.

## Artifact layout

```text
<docs_root>/specs/
├── _learning-log.md
└── <feature-slug>/
    ├── meta.json          # state, gates, tag range, engine (schema: references/plan-template.md)
    ├── usecase.md         # actors, flows, design section, EARS criteria, PL-000 remarks
    ├── analysis.md        # footprint, constraints, risks, decisions, evidence
    ├── plan.md            # phases, tasks, tag map, gates
    ├── agent-impact.md    # before / after
    ├── docs-impact.md     # where docs go and why
    ├── followups.md       # follow-up register
    └── prompts/PL-###.md  # component hand-off prompts
```

Final documentation enhances existing files under the docs root.
A complete, lint-clean sample is in `examples/team-invitations/`.

## Design state

A spec moves through `draft -> designed -> approved -> in-progress -> verified -> documented -> done`
(plus `blocked` and `superseded`). The state lives in `meta.json` and the `Status:` lines, changes only when
the exit gate holds, and is logged in `meta.json` `history`. UI and stateful flows also carry an interaction
state matrix (idle, error, success...) in `usecase.md`. Full lifecycle, transition rules, the skill's own
use case and a worked example: `references/usecase-design-state.md`.

## Analysis engine: Graphify or text search

Graphify maps code, docs and configs into a queryable graph (`graphify query`, `path`, `callers`, `importers`,
`tests`, `affected`, `god-nodes`, `cycles`). It is an optional accelerator.

1. Run `scripts/graphify_probe.py`. Its `engine` is `graphify`, `update`, `build` or `grep`.
2. `update` or `build`: run the command it prints (`graphify update .`, `graphify extract . --code-only`; offline, writes only `graphify-out/`).
3. `grep`: continue with `rg`/`git`. Never block the plan on installing Graphify; offer the install as an optional task.
4. Record the engine in `plan.md` Meta and `meta.json`.
5. `graphify install ...`, `graphify opencode install` and `graphify hook install` edit `AGENTS.md`, `.opencode/` or `.git/hooks`: only as an approved task, followed by an `agent-impact.md` update.

Install steps, command-to-step map, trust rules, privacy and troubleshooting: `references/graphify-integration.md`.

## Workflow

### Step 0 - Load learning, discover, choose mode

Read `<specs>/_learning-log.md` if it exists; apply only lessons relevant to this feature. Run `scripts/discover.py`
and `scripts/graphify_probe.py`. Choose a mode. If the user wants only a plan, stop after `PLAN`.

### Step 1 - Intake the use case

Parse `feature` (stable slug, e.g. `team-invitations`), `name`, `profile` (`quick`, `standard`, `deep`, `custom`),
an optional `component` request and optional `custom` instructions. If `feature` or `name` is missing,
ask at most three questions: What is the feature name? What outcome must it produce? What is explicitly out of scope?
Draft first and ask only what blocks you.

### Step 2 - Analyze agents and paths (ALL nested AGENTS.md)

Read, in order:

1. The root `AGENTS.md` and every nested `AGENTS.md`/`CLAUDE.md` whose directory contains a planned path (`discover.py` lists them all).
2. `.opencode/agents/**/*.md` and any global agent directory if relevant.
3. `opencode.json`/`opencode.jsonc`: `agent(s)`, `skills`, `instructions`, `default_agent`, `permission`, `mcp`.
4. `.opencode/skills/**/SKILL.md` when a planned path touches a skill directory.

Write `agent-impact.md` with: agent ID and definition path; mode and `edit` permission; the instruction scope that applies to each
planned path; whether a path changes an agent ID or an `AGENTS.md` scope; whether permissions or instruction globs need updating.

Path rules: `.opencode/agents/team/reviewer.md` is agent ID `team/reviewer`, so adding, moving or deleting it changes the ID.
A nested `AGENTS.md` governs its own directory, so moving a file can move it into or out of a scope. Skill paths are relative to the
directory containing `SKILL.md`. Instruction globs in `opencode.json` go stale after moves. Record "Before" and "After"; re-run after implementation.

### Step 3 - Analyze the project, docs and components

Follow `references/project-analysis.md` and write `analysis.md` (footprint, constraints, risks, decisions, open questions, each row with a
"Verified how" cell). Search for the feature name and slug, component names, existing `PL-###` tags (`scripts/tags.py used`), related docs,
ADRs, changelogs, tests, fixtures, config and test commands (`discover.py` `verify_commands`).

Placement of docs: `scripts/discover.py --area <area> --tags <PL-a,PL-b> [--edition <e>]` (algorithm in `references/discovery.md`).

Write `docs-impact.md`:

| Tag | Change | Existing doc | Action | Owner |
|---|---|---|---|---|
| PL-### | `<change>` | `<path found by discover.py>` | enhance in place / append / create | `<agent>` |

For component requests: search by name and export (`graphify def <Name>` or `rg`), record `FOUND` with its path or `ADD` and create a plan
task. Never claim a component exists without opening it.

### Step 4 - Write usecase.md

Use `references/plan-template.md`. Include actors, goal, preconditions, main flow, alternate flows, out of scope, a **Design** section
(interaction state matrix and contract decisions), EARS acceptance criteria, and `PL-000` remarks with reasons. Set state `designed`.
Present it for approval (gate G1) before writing the full plan unless the user asked for `AUTO`.

### Step 5 - Write plan.md

Allocate tags: `scripts/tags.py next -n <tasks + a few follow-ups>`. Use `references/plan-template.md`. The plan includes Meta,
summary, agent/path impact, phase map, tasks, tag map, documentation impact, follow-up register and completion gates.

Default phases (resize to the feature; the first is research and the last is close):

| Phase | Purpose |
|---|---|
| P0 | Research, agent impact and path guards |
| P1 | Core contract or data change |
| P2 | Implementation and integration |
| P3 | Verification and tests |
| P4 | Documentation refactor and close |

Phasing tips: one phase per cohesive subsystem when the graph shows communities; contract before consumers; tests after the code
they cover; every acceptance criterion appears in at least one task's `Verify`. Every task has the fields in the template (Feature, Phase,
Tags, Depends on, Paths, Scope, Change, Sample, Verify, Remarks, Comments, Suggest, Enhancement, Follow-up).

### Step 6 - Self-critique and approval gate

Run `python3 scripts/lint_plan.py <spec-dir>` and fix every error; read the warnings. Then check the rubric the linter cannot:

- Scope is clear and bounded; `Out of scope` is written.
- Every path is verified; every task is atomic and independently verifiable.
- Ordering respects dependencies; every criterion maps to a task.
- Agent, path and documentation impact are covered.
- Components are `FOUND` or planned as `ADD`.
- No duplicate or orphan tags; no leaf task without a follow-up decision.

If anything fails, revise before presenting. Set state `approved` only after the developer approves (G1-G4).

### Step 7 - Execute the plan

Only after explicit approval. For each unchecked task: read the task and its `AGENTS.md` scope; implement the smallest change that satisfies it;
run its `Verify`; mark `[x]` (or `[!]` with a reason in Remarks); note any deviation; if a path changed, update the "After" section of
`agent-impact.md`. Keep the tag map in step with the checkbox. Do not skip verification because a task looks simple. If a Graphify graph is in
use, run `graphify update .` before the post-implementation re-check.

### Step 8 - Refactor the plan into project documentation

Use `references/doc-template.md`; do not copy the plan verbatim. Enhance the existing doc in place (overview, usage guide, state matrix,
API, examples, reusable prompts, related tasks and code, remarks, follow-ups, tags). Add `Remarks`, `Tags` and `category:` to old docs when
missing; update the docs index, `AGENTS.md` (only if commands, paths or conventions changed) and any changelog; never delete an old doc without approval.

### Step 9 - Analyze leaf tasks and related code

A **leaf task** is an implementation task (outside the first research and last close phases) that no other non-close task depends on;
`lint_plan.py` prints them. For each leaf: find changed files and symbols; find direct importers and callers (`graphify importers`, `callers`,
`tests` or `rg`); check tests, docs and agent/config paths; look for missing tests, doc drift, duplicated logic, TODOs and path regressions.
Confirm each finding with `rg` before recording it, then write `followups.md`:

| Follow-up | Source leaf | Why | Related code | Suggested action | Priority |
|---|---|---|---|---|---|
| PL-### | PL-### | `<reason>` | `<code-path>` | `<action>` | P1-P3 |

Suggestions may include refactoring duplicated logic, adding tests, documenting a component, updating an agent permission or instruction path,
splitting a large component, accessibility or performance work. Do not implement follow-ups in `FOLLOWUP` mode.

### Step 10 - Close and improve

Append to `<specs>/_learning-log.md`:

```markdown
## <date> - <feature-slug>

- Profile: <profile>
- Engine: graphify | grep
- What worked:
- What failed:
- Next time:
- Proposed skill patch: <patch>. Not applied.
```

Update `meta.json` (state, gates, history). Optionally, after docs are accepted and all tasks are `[x]`, move the spec folder to
`<specs>/archive/<feature-slug>/` with approval.

## Tag rules

- `PL-000` is reserved for plan-level remarks and decisions; tasks, docs and follow-ups use `PL-001` onward.
- A tag is **defined** exactly once (the task header and `Tags:` field). It may be **referenced** in `Depends on`, `Follow-up`, tables and docs.
- A phase may list a range, e.g. `PL-001-PL-006`.
- Follow-ups get new tags; completed tags are never reused.
- Docs trace to tags; tags do not replace full task detail.
- Tags listed under `reserved_tags` in config are canonical and must not be redefined.

## Agent and path analysis checklist

- [ ] Root `AGENTS.md` read; **all nested** `AGENTS.md` for planned paths read.
- [ ] `.opencode/agents/**/*.md` read; `opencode.json(c)` agents, instructions and permissions read.
- [ ] Planned add/move/delete paths checked against agent IDs and instruction scopes.
- [ ] Skill-directory paths checked.
- [ ] Graphify install or hook tasks (if any) reflected in `agent-impact.md`.
- [ ] `agent-impact.md` has Before and After; post-implementation re-check done.

## Component prompt protocol

Trigger on "add a component", "make a component", "found this component", "component: <Name>" or `COMPONENT`.

1. Search by name and export; mark `FOUND` or `ADD`.
2. Add or update a task with the component path, purpose, props or API, and a sample.
3. Write `prompts/PL-###.md` from `references/component-prompt.md`, with every value resolved (real `AGENTS.md` path, real agent ID, real test command).
4. Print the short message the user can paste into an agent.

If the target agent has `edit: deny`, mark the prompt advisory and name a build-capable agent.

## Completion gates

| Gate | Requirement | Evidence |
|---|---|---|
| G1 | Use case approved | developer approval; state `designed` -> `approved` |
| G2 | Plan is self-contained and tags are mapped | `lint_plan.py` passes |
| G3 | Agent and path impact complete | `agent-impact.md` Before/After |
| G4 | Documentation impact complete | `docs-impact.md` names a target for each doc change |
| G5 | Every task verified or explicitly blocked | all `[x]` or `[!]` with reason |
| G6 | Docs refactored and old docs enhanced | doc trace table rows `documented` |
| G7 | Leaf tasks and follow-ups recorded | `followups.md` |
| G8 | Learning log appended | `_learning-log.md` entry |

Stop and report if any gate fails.

## Invocation examples

```text
Use spec-plan-docs to PLAN feature=<slug> name="<Feature Name>".
spec-plan-docs ANALYZE feature=<slug>
spec-plan-docs REFINE feature=<slug>          # enhance and re-lint an existing plan
spec-plan-docs EXECUTE feature=<slug> tag=PL-###
spec-plan-docs COMPONENT feature=<slug> add=<ComponentName> path=<path> sample="<ComponentName prop={value} />"
spec-plan-docs DOCUMENT feature=<slug>
spec-plan-docs FOLLOWUP feature=<slug>
spec-plan-docs AUTO feature=<slug> name="<Feature Name>" profile=standard
```

## References

Read only what the step needs.

| File | Read when |
|---|---|
| `references/plan-template.md` | writing `meta.json`, `usecase.md`, `plan.md` or any task (Steps 4-5) |
| `references/usecase-design-state.md` | writing the design section, changing state, or explaining the skill's own use case |
| `references/project-analysis.md` | ANALYZE mode or Step 3 |
| `references/discovery.md` | placing docs, classifying directories, allocating tags, or working without Python |
| `references/graphify-integration.md` | installing or using Graphify, or deciding between graph and text search |
| `references/doc-template.md` | Step 8 |
| `references/component-prompt.md` | component requests |
| `examples/team-invitations/` | you need the exact shape of every artifact |
| `assets/spec-plan.config.example.json` | the project has reserved tags or non-default directories |
