# Intel Planning

Evidence-driven planning, skill discovery, predictive impact analysis, tamper-evident execution timelines, and **OpenCode skill integration** (merged with spec-plan-docs).

## Overview

Intel Planning is both:

1. **A Python package** (`src/intel_planning/`) for evidence-driven planning — option comparison, hash-chained timelines, skill discovery, predictive forecasts, and Mermaid diagrams.
2. **An OpenCode skill** (`SKILL.md` + `scripts/`) that merges **intel-planning** with **spec-plan-docs** into a unified spec → plan → docs workflow for AI agent projects.

## Features

### Python package (`intel_planning`)

| Module | Purpose |
|--------|---------|
| `options` | `PlanOption`, `compare_options` — weighted execution-option comparison (benefits 40%, risk 25%, effort 15%, cost 10%, dependencies 10%) |
| `tags` | `validate_tags` — validates IP-### task ID format, rejects duplicates |
| `discovery` | `discover_skills` — bounded skill discovery via token-overlap ranking |
| `timeline` | `HashChain` — append-only SHA-256 hash-chained execution timeline with tamper detection |
| `predictive` | `forecast` — evidence-aware heuristic impact forecasts |
| `diagrams` | `dependency_diagram`, `gantt_diagram` — Mermaid diagram generation |

### OpenCode skill (`SKILL.md` + `scripts/`)

Merged **intel-planning** + **spec-plan-docs** with all modes:

| Mode | Purpose |
|------|---------|
| `INTAKE` | Create feature brief, stakeholder list, success criteria |
| `ANALYZE` | Project analysis, agent impact, docs impact, skills used |
| `PLAN` | Full spec → plan with PL-### tags, phases, tasks |
| `DESIGN` | Project design simulation (`project-design.md` + `simulation.md`) |
| `EXECUTE` | Implement tasks, update `progress.md` per tag |
| `DOCUMENT` | Refactor plan into project documentation |
| `FOLLOWUP` | Record leaf-task follow-ups |
| `CLOSE` | Learning log, meta.json done state, archive spec |
| `REORG-DOCS` | Reorganize, dedupe, merge docs per DOC-GROUPING / DOC-CASCADE-CONTRACT / DOC-MAKE-CONTRACT |
| `MCP-INTEGRATE` | Register MCP tool presets, validate stdio commands |
| `AUTO` | All modes behind gates |
| `STATUS` | Execution status across all specs |

### Key artifacts per spec

```
<docs_root>/specs/<feature-slug>/
├── meta.json          # state, gates, tag range, engine
├── usecase.md         # actors, flows, design, EARS criteria
├── analysis.md        # footprint, constraints, risks, decisions
├── plan.md            # phases, PL-### tasks, tag map
├── agent-impact.md    # before / after AGENTS.md scopes
├── docs-impact.md     # doc trace table
├── skills-used.md     # active/disabled/recommended skills
├── progress.md        # Added / Not Added per PL-### tag
├── project-design.md  # planned vs implemented simulation
├── simulation.md      # code/architecture execution trace
├── followups.md       # leaf-task follow-up register
└── requirement-coverage.md # REQ → acceptance → task → code/test evidence
└── prompts/PL-###.md  # component hand-off prompts
```

### Completion gates (G1–G10)

All ten gates must pass before a spec is marked `done`:
- G1: Use case approved
- G2: Plan linted (`lint_plan.py` passes)
- G3: Agent/path impact complete
- G4: Documentation impact complete
- G5: Every task verified or blocked
- G6: Progress tracker current
- G7: Project design complete
- G8: Docs refactored and enhanced
- G9: Leaf tasks and follow-ups recorded
- G10: Learning log appended

## Requirements

Python 3.10+. Runtime uses the standard library.

## Install from GitHub

```bash
python -m pip install "git+https://github.com/mammhoud/intel-planning.git"
```

For a pinned version after a tag exists:

```bash
python -m pip install "git+https://github.com/mammhoud/intel-planning.git@v0.1.0"
```

## Install as OpenCode skill

```bash
# The skill lives at ~/.agents/skills/intel-planning/
# No installation needed — it's loaded by OpenCode automatically
```

## Quick start — Python package

```python
from intel_planning import PlanOption, compare_options
from intel_planning.timeline import HashChain

result = compare_options([
    PlanOption("incremental", "Incremental", 5, 1200, 2, 1, 8),
    PlanOption("rewrite", "Rewrite", 9, 4000, 8, 4, 9),
])
print(result.render())

timeline = HashChain()
timeline.append("task.completed", {"task_id": "IP-001"})
print(timeline.verify())
```

## Quick start — OpenCode skill

```text
intel-planning INTAKE name="Docs Reorganization" goal="Reorganize all docs/"
intel-planning ANALYZE feature=docs-reorganization
intel-planning PLAN feature=docs-reorganization name="Docs Reorganization & Dedupe"
intel-planning DESIGN feature=docs-reorganization
intel-planning EXECUTE feature=docs-reorganization tag=PL-001
intel-planning DOCUMENT feature=docs-reorganization
intel-planning FOLLOWUP feature=docs-reorganization
intel-planning CLOSE feature=docs-reorganization
intel-planning STATUS
```

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/intel-plan.py` | Orchestrator: INTAKE, status, run-mode delegation |
| `scripts/discover.py` | Discover project structure (docs root, AGENTS.md, skills, git status) |
| `scripts/skills_probe.py` | Probe installed skills; write skills-used.md |
| `scripts/tags.py` | Allocate collision-free PL-### tags |
| `scripts/lint_plan.py` | Lint a spec plan directory |
| `scripts/project_design.py` | Generate project-design.md + simulation.md |
| `scripts/_common.py` | Shared constants and discovery helpers |

## Skill activation rules

- **Active**: installed AND domain matches feature AND referenced in project config (`.spec-plan.json`, `skills-lock.json`, `opencode.json`)
- **Disabled**: installed but not referenced in project config OR domain does not match
- **Recommended**: not installed but domain matches feature (optional install via `npx skills add`)

## Docs

- `SKILL.md` — Complete skill documentation (all modes, artifacts, gates)
- `docs/installation.md` — Python package installation
- `docs/planning.md` — Planning alternatives and option comparison
- `docs/timeline-integrity.md` — Hash-chained timeline verification
- `docs/diagrams-and-tags.md` — Mermaid diagrams and IP-### tag conventions
- `docs/intelligence.md` — Skill discovery and predictive reports
- `docs/cost-efficient-planning.md` — Planning profiles, bounded context, requirement traceability, verification, and follow-up quality
- `references/plan-template.md` — meta.json, usecase.md, plan.md schema
- `spec-template/requirement-coverage.md` — requirement traceability and implementation proof
- `docs/cost-efficient-planning.md` — profiles, context budget, verification and follow-ups
- `references/usecase-design-state.md` — Design state lifecycle
- `references/project-analysis.md` — Writing analysis.md
- `references/discovery.md` — Doc placement and directory classification
- `references/skill-discovery.md` — find-skills and activation rules
- `references/progress-tracking.md` — Maintaining progress.md
- `references/project-design.md` — Writing project-design.md + simulation.md
- `references/doc-template.md` — Enhancing project docs
- `references/component-prompt.md` — Component hand-off prompts
- `references/execution-tracking.md` — Tracking across specs
- `references/spec-integration.md` — intel-planning ↔ spec-plan-docs
- `references/mcp-integration.md` — MCP tool presets
- `references/simulation-guide.md` — Simulation format
- `assets/spec-plan.config.example.json` — `.spec-plan.json` config example
- `examples/team-invitations/` — Complete lint-clean sample spec

## Integrity limitation

Hash chaining detects edits and discontinuities relative to a trusted checkpoint. It does not prove actor identity, truthful timestamps, or decision correctness. Sign and independently store checkpoints for stronger audit guarantees.

## Status

Source installation from GitHub is supported. A package-registry release has not yet been published.
