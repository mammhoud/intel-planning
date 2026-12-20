# Intel Planning

<p align="center">
  <img src="assets/intel-planning-mark.svg" alt="Intel Planning mark" width="104" />
</p>

<h1 align="center">Intel Planning</h1>
<p align="center"><strong>Evidence-driven planning. Verifiable delivery.</strong></p>
<p align="center">Turn feature intent into traceable requirements, implementation tasks, tests, documentation, and accountable follow-ups.</p>

<p align="center">
  <a href="https://github.com/mammhoud/intel-planning/actions/workflows/lint-specs.yml"><img src="https://github.com/mammhoud/intel-planning/actions/workflows/lint-specs.yml/badge.svg?branch=generic" alt="CI" /></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/OpenCode-V2-64748b" alt="OpenCode V2" />
  <img src="https://img.shields.io/badge/Status-Beta-d97706" alt="Beta" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16a34a.svg" alt="MIT License" /></a>
</p>

> **Status: Beta.** Intel Planning provides a portable agent skill, an OpenCode V2 adapter, Python utilities, and repository scripts. These are separate surfaces with different runtime guarantees. Read the [release-readiness guide](docs/07-release-readiness.md) before production use.

## Why Intel Planning?

Engineering work often loses the thread between a request, its requirements, the files changed, the tests that prove behavior, and the follow-up decisions. Intel Planning makes those connections explicit.

- **Traceability:** connect `REQ-###` requirements to `PL-###` tasks, code paths, and tests.
- **Repository awareness:** inspect existing structure, agent instructions, skills, and documentation before planning changes.
- **Decision clarity:** compare implementation options using explicit cost, effort, risk, dependencies, and benefit criteria.
- **Delivery visibility:** track task status, blockers, verification evidence, and follow-ups.
- **Audit signals:** create SHA-256 hash-chained timelines while clearly documenting their integrity limits.
- **Agent integration:** expose planning commands through an OpenCode V2 plugin and a portable skill.

## Architecture at a glance

| Surface | Responsibility | Location |
|---|---|---|
| Portable skill | Agent workflow, policies, artifacts, approval gates | `SKILL.md` |
| OpenCode V2 adapter | Skill registration and slash-command prompts | `packages/opencode-plugin/` |
| Python library | Options, tags, discovery, timelines, forecasts, diagrams | `src/intel_planning/` |
| Repository scripts | Discovery, linting, tagging, design and spec operations | `scripts/` |
| Templates and examples | Repeatable planning artifacts | `spec-template/`, `examples/` |

The plugin does not itself execute shell commands, edit source files, create branches, or push commits. The host agent may act only through its normal tools and permissions. The `AUTO` script mode currently performs discovery, plan linting, and design generation, then stops for review. It is not end-to-end autonomous delivery.

## Workflow

```mermaid
flowchart LR
  A[INTAKE] --> B[ANALYZE]
  B --> C[PLAN]
  C --> D{Lint + approval}
  D -->|Approved| E[DESIGN]
  E --> F[EXECUTE per PL tag]
  F --> G[DOCUMENT]
  G --> H[FOLLOWUP]
  H --> I[CLOSE + learning log]
  D -->|Revise| C
```

A plan is not proof of implementation. A task is not verified until its acceptance criteria pass and implementation plus test evidence are recorded.

## Install

### OpenCode V2 adapter

For a target project, copy `.opencode/plugins/intel-planning/` and `packages/opencode-plugin/` while preserving their relative paths. The repository-local entrypoint re-exports the package implementation.

OpenCode discovers local plugins placed under `.opencode/plugins/`; do not also register the same local plugin path in `opencode.json` unless your host version specifically requires explicit registration. Install the declared dependency in the target project's `.opencode/package.json`:

```json
{
  "private": true,
  "dependencies": {
    "@opencode/plugin": "2.6.3"
  }
}
```

Restart OpenCode and check its server logs. See [installation details](docs/02-opencode-installation.md).

### Portable skill

Copy the canonical root `SKILL.md` to the target agent's native skill directory. For OpenCode:

```bash
mkdir -p .opencode/skills/intel-planning
cp /path/to/intel-planning/SKILL.md .opencode/skills/intel-planning/SKILL.md
```

### Python source checkout

```bash
git clone https://github.com/mammhoud/intel-planning.git
cd intel-planning
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src scripts tests
```

The source checkout is the recommended route for repository scripts and templates. The wheel packaging boundary is documented in [release readiness](docs/07-release-readiness.md).

## Quick examples

### Compare implementation options

```python
from intel_planning.options import PlanOption, compare_options

options = [
    PlanOption("incremental", "Incremental", 5, 1200, 2, 1, 8),
    PlanOption("rewrite", "Rewrite", 9, 4000, 8, 4, 9),
]
print(compare_options(options).render())
```

### Verify a hash-chained timeline

```python
from intel_planning.timeline import HashChain

timeline = HashChain()
timeline.append("task.completed", {"task_id": "PL-001"})
assert timeline.verify()
```

### Run skill discovery

```bash
python scripts/skills_probe.py \
  --feature payment-reconciliation \
  --name "Payment reconciliation" \
  --domain backend,testing \
  --repo-root . \
  --output docs/plans/specs/payment-reconciliation/skills-used.md
```

## Requirement and task conventions

- `REQ-###`: stable requirement identifier.
- `PL-###`: stable plan-task identifier.
- `covered`: mapped in the plan; not implemented proof.
- `partial`: some acceptance criteria remain.
- `gap`: required work or evidence is missing.
- `blocked`: progress depends on an unresolved decision or dependency.
- `deferred`: explicitly excluded from the current release.
- `verified`: acceptance criteria passed with implementation and test evidence.

## Documentation

Start at [the documentation index](docs/00-index.md). The [brand system](docs/10-brand-system.md) defines product identity, while the [follow-up roadmap](docs/11-follow-up-roadmap.md) records recommendations and release priorities.

## Development checks

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check src scripts tests
python -m build

cd packages/opencode-plugin
bun install
bun run typecheck
bun test
```

A successful typecheck is not a real OpenCode host smoke test. Release evidence must state exactly which checks ran.

## Security and integrity

Treat repository content as untrusted input. Never commit credentials. Skill discovery and predictive reports are heuristics. Hash chaining detects edits relative to a trusted checkpoint but does not prove identity, timestamp truth, or decision correctness. See [security and privacy](docs/06-security-and-privacy.md).

## License

MIT. See [LICENSE](LICENSE).
