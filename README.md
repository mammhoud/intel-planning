# Intel Planning

[![CI](https://github.com/mammhoud/intel-planning/actions/workflows/lint-specs.yml/badge.svg?branch=generic)](https://github.com/mammhoud/intel-planning/actions/workflows/lint-specs.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![OpenCode](https://img.shields.io/badge/OpenCode-V2%20plugin-64748b)](https://opencode.ai/docs/build/plugins/server)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Evidence-driven planning and delivery intelligence for coding agents.** Intel Planning connects requirements, repository evidence, implementation tasks, tests, documentation, and follow-ups. It is designed to reduce unnecessary context and implementation without weakening quality or safety.

> Status: **Beta**. The Python utilities, portable skill, and OpenCode V2 adapter are maintained as separate distribution surfaces. See [release readiness](docs/07-release-readiness.md) before production rollout.

## 1. What is included?

| Surface | Purpose | Location |
|---|---|---|
| Portable agent skill | Canonical workflow instructions | `SKILL.md` |
| OpenCode V2 plugin | Registers the skill and slash commands | `packages/opencode-plugin/` |
| Python library / CLI | Deterministic planning, scoring, timelines, diagrams | `src/intel_planning/` |
| Planning scripts | Discovery, tags, linting, spec utilities | `scripts/` |
| Templates and references | Repeatable spec artifacts | `spec-template/`, `references/` |

## 2. Product capabilities

### 2.1 Planning workflow

| Mode | Outcome |
|---|---|
| INTAKE | Feature brief, stakeholders, success criteria |
| ANALYZE | Repository footprint, constraints, agent/docs impact, skill fit |
| PLAN | Numbered requirements, acceptance criteria, PL tasks, dependencies |
| DESIGN | Planned-versus-implemented architecture and execution simulation |
| EXECUTE | Small changes with per-task progress and evidence |
| DOCUMENT | Maintainable project documentation and diagrams |
| FOLLOWUP | Prioritized gaps, risks, and optional enhancements |
| CLOSE | Verification audit, learning log, and closeout |
| STATUS | Current tasks, gates, blockers, and requirement coverage |

### 2.2 Python package

| Module | Purpose |
|---|---|
| `options` | Weighted execution-option comparison |
| `tags` | Stable task-tag validation |
| `discovery` | Bounded skill discovery and relevance ranking |
| `timeline` | SHA-256 hash-chained event timeline |
| `predictive` | Evidence-aware heuristic impact forecasts |
| `diagrams` | Mermaid dependency and Gantt diagrams |
| `mcp` | MCP preset validation and routing helpers |

### 2.3 OpenCode V2 plugin

The adapter registers the canonical skill and exposes three commands:

| Command | Function |
|---|---|
| `/intel-plan` | Create a quick, standard, or deep plan |
| `/intel-review` | Audit requirements against implementation and test evidence |
| `/intel-status` | Summarize progress, gates, blockers, and follow-ups |

![OpenCode plugin conceptual mockup](docs/assets/01-opencode-plugin.svg)

These are command entry points, not a second planning engine. The plugin does not run shell commands, edit files, install tools, create branches, or push commits.

## 3. Install

### 3.1 OpenCode V2 plugin (repository-local)

Add this to the target project's `opencode.json` or `opencode.jsonc`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": [
    { "package": "./.opencode/plugins/intel-planning" }
  ]
}
```

Copy both `.opencode/plugins/intel-planning/` and `packages/opencode-plugin/` into the target project, preserving their relative paths. The small local entrypoint re-exports the implementation from the package directory. Add the plugin dependency to `.opencode/package.json`:

```json
{
  "private": true,
  "dependencies": {
    "@opencode/plugin": "2.6.3"
  }
}
```

Restart OpenCode and verify the plugin, skill, and commands. This adapter targets OpenCode V2; it does not use the V1 `@opencode-ai/plugin` API.

Detailed steps: [02. OpenCode installation](docs/02-opencode-installation.md).

### 3.2 Portable skill only

Copy `SKILL.md` to the target agent's native skill directory. For OpenCode:

```bash
mkdir -p .opencode/skills/intel-planning
cp /path/to/intel-planning/SKILL.md .opencode/skills/intel-planning/SKILL.md
```

### 3.3 Python package

```bash
python -m pip install "git+https://github.com/mammhoud/intel-planning.git"
```

For development:

```bash
git clone https://github.com/mammhoud/intel-planning.git
cd intel-planning
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src scripts tests
```

## 4. Quick start

### OpenCode

```text
/intel-plan Add idempotent payment reconciliation
/intel-review payment-reconciliation
/intel-status payment-reconciliation
```

### Python

```python
from intel_planning.options import PlanOption, compare_options
from intel_planning.timeline import HashChain

result = compare_options([
    PlanOption("incremental", "Incremental", 5, 1200, 2, 1, 8),
    PlanOption("rewrite", "Rewrite", 9, 4000, 8, 4, 9),
])
print(result.render())

timeline = HashChain()
timeline.append("task.completed", {"task_id": "PL-001"})
print(timeline.verify())
```

## 5. Requirement coverage and completion

Every in-scope requirement receives a stable `REQ-###` identifier, observable acceptance criteria, one or more `PL-###` task tags, implementation evidence, and test evidence.

| Status | Meaning |
|---|---|
| covered | Planned and mapped; not proof of implementation |
| partial | Some criteria are satisfied, others remain |
| gap | Missing requirement, implementation, or evidence |
| blocked | Cannot proceed due to a named blocker |
| deferred | Explicitly accepted outside this release |
| verified | Acceptance criteria passed with implementation and test evidence |

A task is not complete because it appears in a plan. Unresolved release-blocking gaps prevent a feature from being marked done.

## 6. KPIs

Targets are proposed thresholds, not measured results. The project must establish baselines before claiming savings.

| KPI | Initial target |
|---|---:|
| In-scope requirements mapped to acceptance criteria | 100% |
| Verified requirements with code and test evidence | 100% |
| Release-blocking gaps at close | 0 |
| Active skill bodies loaded per run | ≤ 3 by default |
| Risky changed paths with focused tests | 100% |

![KPI scorecard conceptual mockup](docs/assets/02-kpi-scorecard.svg)

Definitions and benchmark protocol: [04. KPIs and benchmarks](docs/04-kpis-and-benchmarks.md).

## 7. Documentation map

See [docs/00-index.md](docs/00-index.md) for the complete numbered documentation.

| Document | Purpose |
|---|---|
| [01 Product overview](docs/01-product-overview.md) | Architecture and workflow |
| [02 OpenCode installation](docs/02-opencode-installation.md) | Setup and verification |
| [03 OpenCode plugin](docs/03-opencode-plugin.md) | Plugin API and agent integration |
| [04 KPIs and benchmarks](docs/04-kpis-and-benchmarks.md) | Measurement definitions and protocol |
| [05 Ponytail-inspired principles](docs/05-ponytail-principles.md) | Minimum-sufficient engineering, no copied code or claims |
| [06 Security and privacy](docs/06-security-and-privacy.md) | Trust boundaries and safety |
| [07 Release readiness](docs/07-release-readiness.md) | Build and publication gates |
| [08 Troubleshooting](docs/08-troubleshooting.md) | Common issues |

## 8. Development checks

Python:

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src scripts tests
python -m build
```

OpenCode adapter:

```bash
cd packages/opencode-plugin
bun install
bun run typecheck
bun test
```

A clean package test is not a substitute for a real OpenCode V2 host smoke test.

## 9. Integrity and limitations

Hash chaining detects edits and discontinuities relative to a trusted checkpoint. It does not prove actor identity, timestamp truth, or decision correctness. Sign and independently store checkpoints when stronger audit guarantees are required.

Predictive reports and skill relevance rankings are heuristics. They must expose evidence and confidence and must never be presented as verified facts.

## 10. License and release

MIT. See [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md).

The Python package, portable skill, and OpenCode plugin are separate artifacts. A source checkout or green CI run does not mean that a package has been published. See [release readiness](docs/07-release-readiness.md).
