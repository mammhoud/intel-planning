# Intel Planning

<p align="center">
  <img src="assets/intel-planning-mark.svg" alt="Intel Planning mark" width="104" />
</p>

<h1 align="center">Intel Planning</h1>
<p align="center"><strong>Evidence-driven planning. Verifiable delivery.</strong></p>
<p align="center">Turn feature intent into traceable requirements, implementation tasks, tests, documentation, and accountable follow-ups.</p>

<p align="center">
  <a href="https://github.com/mammhoud/intel-planning/actions/workflows/lint-specs.yml"><img src="https://github.com/mammhoud/intel-planning/actions/workflows/lint-specs.yml/badge.svg?branch=main" alt="CI" /></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/OpenCode-V2-64748b" alt="OpenCode V2" />
  <img src="https://img.shields.io/badge/Status-Beta-d97706" alt="Beta" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16a34a.svg" alt="MIT License" /></a>
</p>

> **Status: Beta.** Intel Planning provides a portable agent skill, an OpenCode V2 adapter, Python utilities, and repository scripts. These are separate surfaces with different runtime guarantees. Read the [release-readiness guide](docs/07-release-readiness.md) before production use.

## Visual intelligence reports

Generate a single-file interactive HTML report with graph topology, critical path, impact ranking, task and requirement tables, risk registers, evidence, decisions, and spec portfolio metrics:

```bash
intel-planning report --input analysis.json --output reports/analysis.html
intel-planning report --repo-root . --output reports/portfolio.html
intel-planning report --input analysis.json --output reports/offline.html --no-cdn
```

The report embeds its data, styles, and JavaScript in one HTML artifact. Optional CDN assets use Tailwind Browser v4, daisyUI v5 CSS/themes, Inter, and Chart.js; `--no-cdn` keeps the report offline-capable. FlyonUI was not selected because its official installation requires a Tailwind build and does not provide CDN support. See [visual reports and graph intelligence](docs/visual-reports-and-graph-intelligence.md).

## Interactive feature tour

Open the [rendered interactive preview](https://htmlpreview.github.io/?https://github.com/mammhoud/intel-planning/blob/main/examples/feature-tour-report.html), inspect the [HTML artifact](examples/feature-tour-report.html) or its [JSON input payload](examples/feature-tour-analysis.json), and follow the [regeneration guide](docs/visual-report-demo.md). The rendered preview uses a third-party HTML preview proxy; do not enter sensitive information there. All example metrics and records are synthetic.

## Why Intel Planning?

Engineering work often loses the thread between a request, its requirements, the files changed, the tests that prove behavior, and the follow-up decisions. Intel Planning makes those connections explicit.

- **Traceability:** connect `REQ-###` requirements to `PL-###` tasks, code paths, and tests.
- **Repository awareness:** inspect existing structure, agent instructions, skills, and documentation before planning changes.
- **Decision clarity:** compare implementation options using explicit cost, effort, risk, dependencies, and benefit criteria.
- **Delivery visibility:** track task status, blockers, verification evidence, and follow-ups.
- **Audit signals:** create SHA-256 hash-chained timelines while clearly documenting their integrity limits.
- **Agent integration:** expose planning commands through an OpenCode V2 plugin and a portable skill.
- **Result refinement:** tune generated artifacts with deterministic cleanup, configurable structural checks, and machine-readable findings before approval.
- **Deprecation intelligence:** reconcile feature removals across plans using source-verified dates, lifecycle tags, replacement links and dependency updates.
- **Project lens and role delegation:** inspect real manifests, toolchains and project conventions, then assign bounded file ownership to verified engineering roles and levels.
- **Cost-aware coding prompts:** create small, evidence-backed hand-offs inspired by minimum-sufficient engineering, without removing quality or security checks.
- **Automatic attribute selection:** infer workflow, risk, scope, profiles, lenses, and tags from task and verified repository evidence, with confidence and review gates.
- **Recoverable context selection:** prioritize source-backed evidence, fingerprint included context, and preserve exact recovery handles for omitted records.
- **Prompt compilation:** assemble required outcomes, constraints, acceptance criteria, and verification before optional context.
- **Reusable workflow blocks:** apply consistent investigation, patch, migration, deprecation, documentation, release, and closeout contracts.
- **Evaluation and cost accounting:** compare provider usage, quality, rework, context, and recovery without inventing savings.

## Architecture at a glance

| Surface | Responsibility | Location |
|---|---|---|
| Portable skill | Agent workflow, policies, artifacts, approval gates | `SKILL.md` |
| OpenCode V2 adapter | Skill registration and slash-command prompts | `packages/opencode-plugin/` |
| Python library | Options, automatic attribute selection, context/prompt compilation, workflows, evidence, timelines, forecasts and result tuning | `src/intel_planning/` |
| Repository scripts | Discovery, linting, tagging, design and spec operations | `scripts/` |
| Context and prompt utilities | Recoverable context selection and required-first prompt compilation | `src/intel_planning/context.py`, `prompt_compiler.py` |
| Workflow catalog | Reusable change-shape blocks and exit evidence | `src/intel_planning/workflow_blocks.py` |
| Templates and examples | Repeatable planning artifacts | `spec-template/`, `examples/` |

The skill also provides a deprecation lifecycle, project environment lens, role/file ownership matrix, attribute-driven workflow matrix, and bounded coding prompt contract. See [cost-efficient planning](docs/cost-efficient-planning.md), [deprecation lifecycle](references/deprecation-lifecycle.md), [project lens and roles](references/project-lens-and-roles.md), [workflow matrix](references/workflow-matrix.md), and [prompt workflow](references/prompt-ponytail.md).

The plugin does not itself execute shell commands, edit source files, create branches, or push commits. The host agent may act only through its normal tools and permissions. The `AUTO` script mode currently performs discovery, plan linting, and design generation, then stops for review. It is not end-to-end autonomous delivery.
The skill also provides a deprecation lifecycle, project environment lens, role/file ownership matrix, attribute-driven workflow matrix, recoverable context selection, prompt compilation, reusable workflow blocks, and benchmark contracts. See [cost-efficient planning](docs/cost-efficient-planning.md), [context intelligence](docs/context-intelligence.md), [prompt compiler](docs/prompt-compiler-and-workflow-blocks.md), [evaluation and cost](docs/evaluation-and-cost.md), [deprecation lifecycle](references/deprecation-lifecycle.md), [project lens and roles](references/project-lens-and-roles.md), [workflow matrix](references/workflow-matrix.md), and [prompt workflow](references/prompt-ponytail.md).
The skill also provides a deprecation lifecycle, project environment lens, role/file ownership matrix, automatic workflow/lens/profile/tag selection, recoverable context selection, prompt compilation, reusable workflow blocks, and benchmark contracts. See [automatic selection](docs/automatic-selection.md), [cost-efficient planning](docs/cost-efficient-planning.md), [context intelligence](docs/context-intelligence.md), [prompt compiler](docs/prompt-compiler-and-workflow-blocks.md), [evaluation and cost](docs/evaluation-and-cost.md), [deprecation lifecycle](references/deprecation-lifecycle.md), [project lens and roles](references/project-lens-and-roles.md), [workflow matrix](references/workflow-matrix.md), and [prompt workflow](references/prompt-ponytail.md).

### Improvement scope at a glance

![Indicative distribution of the improvement work](docs/assets/05-improvement-overview.svg)

*The percentages are an approximate editorial breakdown of the implemented improvement scope. They are not benchmark results, measured productivity gains, token savings, or accuracy scores.*

### Automatic selection flow

![Evidence-driven automatic attribute selection flow](docs/assets/06-automatic-selection.svg)

The selector is deterministic rules-based guidance. It ranks explicit choices and supplied repository evidence ahead of bounded task-language heuristics, then returns selected attributes with reasons and review requirements. It does not crawl repositories or verify facts that its caller has not supplied.

The plugin does not itself execute shell commands, edit source files, create branches, or push commits. The host agent may act only through its normal tools and permissions. The `AUTO` script mode currently performs discovery, plan linting, and design generation, then stops for review. It is not end-to-end autonomous delivery.

## Adaptive learning and guarded execution

The Python API now includes evidence-linked outcome ranking and an approval-aware action executor. Learning is advisory and cannot lower risk or remove mandatory safeguards. Execution uses explicit host handlers, dependency checks, approval gates, and mandatory verification; it does not run arbitrary shell commands. See [adaptive learning and execution](docs/adaptive-learning-execution.md).

The integrated **Adaptive Planning Controller** now connects the selector, reviewed PL-task outcomes, integrity-checked learning history, accuracy/rework metrics, recurring error-pattern detection, benchmarked rule proposals, and guarded execution:

```bash
intel-planning adaptive status
intel-planning adaptive verify
```

The Python API runs `ANALYZE → PLAN → EXECUTE → VERIFY → LEARN`. It automatically loads and validates `.intel-planning/adaptive-learning.jsonl`, learns only from reviewed labels with evidence, and requires an explicit approval after a candidate selector passes its benchmark. Approval and go/no-go gates remain outside the learning system. See [Adaptive Planning Controller](docs/adaptive-learning-execution.md).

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

Planning depth and task execution are separate decisions. A profile determines **how much analysis is required**; a tasking profile determines **how work is divided and controlled**. Neither profile bypasses approval, acceptance criteria, or verification.

### Planning profiles

| Profile | Scope and risk | Required outputs | Typical use |
|---|---|---|---|
| `micro` | One obvious, reversible, very-low-risk edit | Scope, one task, one acceptance check | Typo, isolated config value, small wording correction |
| `quick` | One bounded, low-risk behavior change with known paths | Brief, ordered tasks, acceptance checks, focused tests, explicit gaps | Small bug fix or isolated API validation |
| `standard` | Several related files, moderate uncertainty, or a normal feature | Requirements, REQ-to-PL traceability, impact analysis, dependencies, risks, verification plan, relevant diagrams | Cross-file feature within one application |
| `deep` | High uncertainty, architecture, migration, or broad integration | Standard outputs plus alternatives, failure modes, simulation, staged verification, rollout and rollback | Database redesign, external integration, major refactor |
| `critical` | High-consequence security, financial, privacy, compliance, or continuity impact | Deep outputs plus threat/abuse analysis, independent review, recovery evidence, audit trail, explicit go/no-go | Authorization boundary, financial ledger, sensitive-data migration |

Use the lowest profile that safely covers the change. A long prompt is not automatically a deep project. Raise the profile when repository evidence reveals higher impact, uncertainty, or hidden dependencies.

### Tasking profiles

| Tasking profile | Coordination model | Use when | Required safeguards |
|---|---|---|---|
| `atomic` | One small task at a time | A single isolated change | Small diff, focused check, revert path |
| `sequential` | Dependency-ordered tasks | Shared state, schema, interfaces, or tightly coupled components | Declare dependencies; verify prerequisites before downstream work |
| `parallel` | Independent bounded work streams | Separate components with low file/state contention | Assign file ownership; avoid concurrent edits; run integration checks |
| `gated` | Human-approved phases and checkpoints | Security, production, data, migration, or release-critical work | Approval before implementation; evidence at every gate; recovery plan |

A planning profile and tasking profile can be paired. For example, `deep + sequential` is appropriate for a multi-stage migration; `critical + gated` is appropriate for a high-consequence security change.

### Profile selection API

The repository package exposes a transparent rules-based recommendation. It is not an ML model and does not replace engineering judgment:

```python
from intel_planning.profiles import recommend_profiles

planning, tasking = recommend_profiles(
    risk="critical",
    scope="cross-system",
    uncertainty="high",
)
assert (planning, tasking) == ("critical", "gated")
```

List all profiles from a source checkout or installed package:

```bash
intel-planning profiles
```

Create a spec using a supported planning profile:

```bash
intel-planning init payment-validation --name "Payment validation" --profile quick
```

### Quick Plan: end-to-end example

**Request:** Reject malformed email addresses in an existing user API endpoint without changing the response contract for valid requests.

Quick is appropriate only after discovery confirms that this is one bounded change, the endpoint and tests are known, and no authentication, schema migration, or cross-service behavior is affected.

**1. Establish the baseline and discover the real paths**

```bash
git status --short --branch
git rev-parse HEAD
rg -n "email|EmailStr|validate_email" .
```

Read the root instructions and only nested `AGENTS.md` or `CLAUDE.md` files that govern the discovered paths. Inspect the endpoint, validation definition, existing error response, and nearest tests. Do not copy the illustrative paths below into a plan until they have been confirmed in the target repository.

**2. Example plan after paths have been verified**

| ID | Task | Evidence required | Acceptance |
|---|---|---|---|
| REQ-001 | Reject malformed email input | Existing endpoint contract and validation code | Invalid email receives the established validation error |
| PL-001 | Inspect endpoint and validation flow | Verified path, symbol, and current behavior | Existing success and error behavior documented |
| PL-002 | Add validation using project conventions | Focused source diff | Valid input behavior remains unchanged |
| PL-003 | Add regression tests | Test path and test names | Valid, malformed, missing, and boundary inputs covered |
| PL-004 | Run focused tests and review diff | Exact command and exit status | Focused tests pass; no unrelated changes |

**3. Fingerprint the code used by the analysis**

After confirming the actual source and test paths, create a SHA-256 evidence manifest. Replace the example paths with the paths discovered in your repository:

```bash
intel-planning evidence snapshot \
  --repo-root . \
  --paths src/users/api.py src/users/schemas.py tests/test_users_api.py \
  --base-commit "$(git rev-parse HEAD)" \
  --analysis-id "email-validation-001" \
  --output .intel-planning/email-validation.evidence.json
```

The manifest stores relative paths, file sizes, SHA-256 digests, the optional base commit, and analysis ID. It does **not** store source contents, environment variables, credentials, or secrets. Keep the manifest with the planning record if you need to reproduce the analysis.

Check whether the analyzed files still match before relying on the plan:

```bash
intel-planning evidence verify \
  --repo-root . \
  --manifest .intel-planning/email-validation.evidence.json
```

A changed or missing file makes verification fail. Re-run the relevant analysis and refresh the manifest after intentional source changes. A matching hash proves byte equality with that manifest, not correctness, authorship, or that tests passed.

**4. Store a decision in hash-chained project memory**

```python
from pathlib import Path

from intel_planning.evidence import read_manifest
from intel_planning.memory import ProjectMemory

manifest = read_manifest(".intel-planning/email-validation.evidence.json")
memory = ProjectMemory()

memory.remember(
    "Preserve the existing API validation error format",
    "The endpoint contract is consumed by existing clients.",
    evidence_manifest_sha256=manifest_digest(manifest),
    source_hashes={
        item["path"]: item["sha256"]
        for item in manifest["files"]
    },
    tags=["api", "compatibility", "email-validation"],
)

Path(".intel-planning/project-memory.jsonl").write_text(
    memory.to_jsonl() + "\n",
    encoding="utf-8",
)
```

Reload and verify memory before using it in a later planning run:

```python
from pathlib import Path
from intel_planning.memory import ProjectMemory

memory = ProjectMemory.from_jsonl(
    Path(".intel-planning/project-memory.jsonl").read_text(encoding="utf-8")
)
valid, message = memory.verify()
if not valid:
    raise RuntimeError(f"Project memory integrity check failed: {message}")

for record in memory.find("validation error"):
    print(record.payload["decision"], record.payload["evidence_manifest_sha256"])
```

Memory is explicit project knowledge: decisions, rationale, tags, and references to source evidence. It does not silently absorb every conversation or automatically treat old decisions as current truth. Re-check the referenced evidence manifest before reusing a memory entry after code changes.

**5. Verify implementation, not just the plan**

```bash
pytest <verified-focused-test-path>
git diff --check
git diff --stat
```

Record the actual command, exit status, commit, and relevant test names. Mark a requirement `verified` only after implementation evidence and test evidence are both recorded.

### When Quick should escalate

Escalate to `standard` when work crosses application boundaries or has moderate uncertainty. Escalate to `deep` for architecture changes, migrations, broad integrations, or high uncertainty. Use `critical` for high-consequence security, privacy, financial, compliance, or continuity work. Use `gated` tasking whenever implementation needs explicit approval checkpoints.

### Evidence, memory, and context efficiency

- Record the branch, base commit, and dirty state before analysis.
- Hash only relevant, verified source paths. Avoid hashing build output, secrets, caches, or generated artifacts.
- Keep the evidence manifest and memory log in a project-controlled location with appropriate access controls.
- Reuse analysis only while requirements and the referenced source hashes remain unchanged.
- If a file hash changes, mark dependent findings stale and re-analyze the affected area.
- Discover skills once per run; read only relevant skills and map them to concrete tasks.
- Track cost proxies such as files/bytes scanned, skills read, and artifacts reused. Do not claim token savings without measurements.
- Generate diagrams only when they clarify a real dependency, sequence, architecture, or decision.

### Profile selection at a glance

```mermaid
flowchart TD
  A[New request] --> B{High-consequence impact?}
  B -->|Yes| C[Critical + gated]
  B -->|No| D{Architecture, migration, or broad integration?}
  D -->|Yes| E[Deep + sequential or gated]
  D -->|No| F{Cross-file or moderate uncertainty?}
  F -->|Yes| G[Standard + sequential or parallel]
  F -->|No| H{Tiny and reversible?}
  H -->|Yes| I[Micro + atomic]
  H -->|No| J[Quick + atomic]
  I --> K{Complexity discovered?}
  J --> K
  K -->|Yes| F
  K -->|No| L[Focused implementation and verification]
```

## Tune generated results before approval

The result tuner adds a controlled post-generation pass for plans, analyses, reviews, and documentation. It has three profiles:

| Profile | What it changes or checks |
|---|---|
| `minimal` | Normalize line endings, trailing spaces, and excessive blank lines |
| `standard` | Minimal cleanup plus exact duplicate-bullet removal and placeholder warnings |
| `strict` | Standard cleanup plus errors for missing required headings and unresolved TODO/TBD/FIXME markers |

The CLI preserves the original file and writes a sibling `.tuned.md` file unless `--output` is supplied:

```bash
intel-planning tune docs/plans/specs/payment/plan.md \
  --profile strict \
  --require-heading "Requirements" \
  --require-heading "Acceptance Criteria" \
  --require-heading "Verification" \
  --report .intel-planning/plan-tuning-report.json
```

Use the API when an agent needs to inspect findings before writing the result:

```python
from pathlib import Path
from intel_planning.result_tuning import ResultTuner

source = Path("plan.md")
report = ResultTuner(
    "strict", required_headings=["Requirements", "Acceptance Criteria", "Verification"]
).tune(source.read_text(encoding="utf-8"))

if report.passed:
    Path("plan.tuned.md").write_text(report.tuned, encoding="utf-8")
else:
    for issue in report.issues:
        print(issue.severity, issue.code, issue.message)
```

Tuning is deterministic formatting and structural review, not semantic rewriting. It never invents missing content or replaces plan lint, evidence verification, or human approval.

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
valid, reason = timeline.verify()
assert valid, reason
```

### Fingerprint source files and verify analysis freshness

```bash
intel-planning evidence snapshot \
  --repo-root . \
  --paths src/intel_planning/timeline.py tests/test_core.py \
  --base-commit "$(git rev-parse HEAD)" \
  --analysis-id "timeline-review" \
  --output .intel-planning/timeline.evidence.json

intel-planning evidence verify \
  --repo-root . \
  --manifest .intel-planning/timeline.evidence.json
```

A manifest contains relative paths, byte sizes, and SHA-256 hashes, not source contents. Verification exits non-zero if a file is missing or its content/size differs. Re-run analysis for changed evidence; matching hashes do not prove code correctness or test success.

### Link project memory to the exact code evidence

```python
from pathlib import Path
from intel_planning.evidence import read_manifest
from intel_planning.memory import ProjectMemory

manifest = read_manifest(".intel-planning/timeline.evidence.json")
memory = ProjectMemory()
memory.remember_from_manifest(
    "Keep timeline verification deterministic",
    "The planning audit relies on stable integrity checks.",
    manifest,
    tags=["timeline", "integrity"],
)
Path(".intel-planning/project-memory.jsonl").write_text(
    memory.to_jsonl() + "\n", encoding="utf-8"
)

loaded = ProjectMemory.from_jsonl(
    Path(".intel-planning/project-memory.jsonl").read_text(encoding="utf-8")
)
valid, reason = loaded.verify()
assert valid, reason
assert loaded.verify_against_manifest(".", manifest)[0]
```

Project memory is explicit decision history, not automatic chat capture. Verify its hash chain and call verify_against_manifest(root, manifest) to re-check the referenced source files before reusing a decision against a newer checkout.

### Select planning and tasking profiles

```python
from intel_planning.profiles import recommend_profiles

planning, tasking = recommend_profiles(
    risk="high", scope="multi", uncertainty="medium"
)
print(planning, tasking)  # deep, gated
```

Use `intel-planning profiles` to list all supported profiles. Planning profiles are `micro`, `quick`, `standard`, `deep`, and `critical`; tasking profiles are `atomic`, `sequential`, `parallel`, and `gated`.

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

Start at [the documentation index](docs/00-index.md). The [follow-up roadmap](docs/11-follow-up-roadmap.md) records recommendations and release priorities.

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
