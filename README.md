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

## Planning profiles

Intel Planning supports three risk-based planning profiles. Choose the smallest profile that can cover the change safely. The profile controls the depth of discovery and the expected planning artifacts; it does not lower the acceptance or verification standard.

| Profile | Choose it when | Expected planning output | Typical analysis depth |
|---|---|---|---|
| `quick` | One bounded, low-risk change with known paths and limited uncertainty | Short task brief, ordered tasks, acceptance checks, focused verification, and an explicit gap list | Relevant instructions, narrow searches, affected files and symbols |
| `standard` | A cross-file feature, moderate uncertainty, or several related components | Structured spec artifacts, requirement-to-task traceability, focused impact analysis, dependencies, risks, and useful diagrams | Relevant project areas, integrations, dependencies, tests, and documentation |
| `deep` | Security-sensitive work, data migrations, architecture changes, broad integrations, or high uncertainty | Standard artifacts plus option comparison, deeper risk analysis, simulation, staged verification, and decision records | Broader architecture and dependency analysis, alternatives, failure modes, and rollout concerns |

A long prompt does not automatically require `deep`. Select by scope, uncertainty, and impact. Escalate when repository evidence reveals that the initial profile is insufficient.

### Quick Plan: what it does

Quick Plan is a scope-controlled workflow for a small change. It reduces unnecessary discovery and documentation, not engineering safeguards.

1. **Confirm the task boundary.** Restate the requested behavior, what is in scope, and what must remain unchanged.
2. **Capture a small baseline.** Record the current branch, base commit, and dirty working-tree state before planning.
3. **Inspect only relevant context.** Read root instructions and the nested `AGENTS.md` or `CLAUDE.md` files governing the affected paths. Search for the relevant route, function, component, or test rather than dumping the repository.
4. **Identify the smallest affected surface.** List verified files and symbols. Mark files that do not exist yet as `(new)`; never invent paths.
5. **Write actionable tasks.** Each task states the requirement, intended change, target path, and verification. Use stable `REQ-###` and `PL-###` identifiers when the spec workflow requires them.
6. **Define observable acceptance checks.** State what must pass and what must not regress. Include focused tests or a justified reason why a test is not applicable.
7. **Record gaps and risks.** Make unknowns, assumptions, blockers, and excluded work visible instead of silently treating them as solved.
8. **Stop at the approval gate.** Planning does not authorize source edits. The plan must pass the applicable lint and receive human approval before implementation.

Quick Plan deliberately avoids full architecture simulations, broad dependency inventories, multiple option matrices, and large Gantt diagrams when they add no decision value. If a change touches multiple subsystems, sensitive data, migrations, authorization boundaries, or uncertain integrations, escalate to `standard` or `deep`.

### Quick Plan example: fix API email validation

**Request:** Reject malformed email addresses in an existing user API endpoint without changing the response contract for valid requests.

**Illustrative scope** (the actual paths must be confirmed in the target repository):

| Area | Inspect | Expected result |
|---|---|---|
| API endpoint | Existing request handler | Invalid input is rejected consistently |
| Validation schema | Current email field definition | Validation follows the project's existing conventions |
| API tests | Existing endpoint test module | Valid and invalid cases are covered |

**Example plan output:**

```text
Decision: Use Quick Plan
Reason: One bounded validation change; affected endpoint and tests are known.

REQ-001: The endpoint must reject malformed email addresses.
PL-001: Inspect current endpoint and validation behavior.
PL-002: Add or correct validation using the existing project convention.
PL-003: Add tests for valid, malformed, missing, and boundary inputs.
PL-004: Run the focused test module and record the result.

Acceptance:
- A valid email follows the existing successful response path.
- A malformed email is rejected using the existing error format.
- Missing input follows the documented required-field behavior.
- Existing endpoint tests continue to pass.

Risks:
- Do not change unrelated registration or authentication behavior.
- Check whether clients depend on the current error response shape.

Gaps:
- Confirm the real endpoint, schema, and test paths before implementation.
- Record any uncovered compatibility behavior.
```

The paths above are intentionally described by role, not presented as verified repository paths. A real plan must discover and cite the actual paths and symbols before assigning implementation tasks.

### When Quick should escalate

Escalate the profile if discovery finds any of the following:

- The change crosses multiple applications, services, or independently owned components.
- A database schema change, migration, backfill, or rollback is needed.
- Authentication, authorization, tenant isolation, personal data, or security boundaries are affected.
- External integrations, asynchronous processing, retries, idempotency, or concurrency change.
- Requirements are ambiguous or acceptance criteria cannot be made observable.
- The focused test surface cannot provide enough confidence in compatibility.

Use `standard` for moderate cross-component work. Use `deep` when failure impact or uncertainty warrants architecture analysis, explicit alternatives, simulation, and staged verification. Escalation is a planning decision; it must not be described as an automatic runtime feature unless a tested implementation enforces it.

### Context-efficiency rules

The profiles share the same evidence discipline:

- Read only instructions that govern the affected paths.
- Search narrowly and inspect relevant symbols or line ranges.
- Discover skills once per planning run; read only the most relevant skills and map them to concrete tasks.
- Reuse analysis only while the source commit, branch context, and requirements remain unchanged.
- Generate diagrams only when they clarify dependencies, sequencing, architecture, or a decision.
- Track cost proxies such as files and bytes scanned, skills read, and artifacts reused. Do not claim token or time savings without measurements.
- Revalidate evidence after relevant source or requirement changes.

### Profile selection at a glance

```mermaid
flowchart TD
  A[New request] --> B{One bounded, low-risk change?}
  B -->|Yes| C[Quick]
  B -->|No| D{Cross-file work or moderate uncertainty?}
  D -->|Yes| E[Standard]
  D -->|No| F[Deep]
  C --> G{New risk or complexity discovered?}
  G -->|No| H[Focused plan + acceptance checks]
  G -->|Yes| D
  E --> I{Security, migration, architecture, or broad integration risk?}
  I -->|Yes| F
  I -->|No| J[Traceable plan + focused diagrams]
  F --> K[Alternatives + risk analysis + staged verification]
```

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
