# Intel Planning documentation

**Product:** Intel Planning  
**Documentation version:** 0.3.1 (documentation refresh)  
**Lifecycle:** Beta  
**Canonical repository:** https://github.com/mammhoud/intel-planning  
**Canonical branch:** `main`

Intel Planning is an evidence-driven planning and delivery toolkit for coding agents and engineering teams. This index separates product behavior, integration instructions, measurement policy, and planned improvements.

## Start here

| Need | Read |
|---|---|
| Understand the product and boundaries | [01. Product overview](01-product-overview.md) |
| Install the OpenCode V2 adapter | [02. OpenCode installation](02-opencode-installation.md) |
| Extend or troubleshoot the plugin | [03. OpenCode plugin](03-opencode-plugin.md) |
| Measure outcomes honestly | [04. KPIs and benchmarks](04-kpis-and-benchmarks.md) |
| Apply minimum-sufficient engineering | [05. Engineering principles](05-ponytail-principles.md) |
| Review trust boundaries | [06. Security and privacy](06-security-and-privacy.md) |
| Prepare a release | [07. Release readiness](07-release-readiness.md) |
| Diagnose setup issues | [08. Troubleshooting](08-troubleshooting.md) |
| Understand workflow logic and gates | [09. Action logic](09-action-logic.md) |
| Track recommendations and next steps | [11. Follow-up roadmap](11-follow-up-roadmap.md) |

## Supporting guides

| Guide | Scope |
|---|---|
| [Installation](installation.md) | Python, skill, and plugin installation |
| [Intelligence](intelligence.md) | Skill discovery and predictive Python API |
| [Planning](planning.md) | Option comparison and planning decisions |
| [Diagrams and tags](diagrams-and-tags.md) | PL tags, dependency diagrams, Gantt charts |
| [Visual reports and graph intelligence](visual-reports-and-graph-intelligence.md) | Graph engines, dashboards, and one-file HTML reports |
| [MCP](mcp.md) | MCP presets and validation helpers |
| [Timeline integrity](timeline-integrity.md) | Hash-chained event records and verification |
| [Cost-efficient planning](cost-efficient-planning.md) | Profiles, evidence freshness, deprecation, role delegation and bounded prompts |
| [Deprecation lifecycle](../references/deprecation-lifecycle.md) | Source-verified dates, deprecated task tags and plan reconciliation |
| [Project lens and roles](../references/project-lens-and-roles.md) | Environment discovery, file-type ownership and competency levels |
| [Ponytail-inspired prompt workflow](../references/prompt-ponytail.md) | Minimum-sufficient coding and cost-aware hand-offs |
| [Cost-efficient planning](cost-efficient-planning.md) | Profiles, evidence freshness, deprecation, role delegation and bounded prompts |
| [Context intelligence](context-intelligence.md) | Selective context, fingerprints, and recoverable omissions |
| [Automatic attribute selection](automatic-selection.md) | Evidence-based workflow, lens, profile, and tag selection |
| [Adaptive Planning Controller](adaptive-learning-execution.md) | Integrity-checked learning, selection metrics, rule benchmarks, and gated orchestration |
| [Prompt compiler and workflow blocks](prompt-compiler-and-workflow-blocks.md) | Prompt budgets, required sections, and reusable workflows |
| [Evaluation and cost accounting](evaluation-and-cost.md) | Quality gates, provider usage, benchmark protocol, and privacy |
| [Deprecation lifecycle](../references/deprecation-lifecycle.md) | Source-verified dates, deprecated task tags and plan reconciliation |
| [Project lens and roles](../references/project-lens-and-roles.md) | Environment discovery, file-type ownership and competency levels |
| [Ponytail-inspired prompt workflow](../references/prompt-ponytail.md) | Minimum-sufficient coding and cost-aware hand-offs |
| [Workflow matrix](../references/workflow-matrix.md) | Workflow selection, attribute lenses, tags and role delegation |
| [Versioning](versioning.md) | Semantic versioning policy |
| [Publishing](publishing.md) | Build and publication workflow |

## Product surfaces

- Portable agent skill: `SKILL.md`
- OpenCode V2 adapter: `packages/opencode-plugin/`
- Python package: `src/intel_planning/`
- Source-checkout scripts: `scripts/`
- Spec templates: `spec-template/`
- Examples: `examples/`

## Status vocabulary

| Term | Meaning |
|---|---|
| Implemented | Source code or instructions exist. |
| Tested | A named test was executed and its result recorded. |
| Verified | Acceptance criteria passed with implementation and test evidence. |
| Heuristic | Evidence-informed estimate, not a guaranteed prediction. |
| Manual | Requires an agent/operator to perform and verify the step. |
| Beta | Evaluation-ready, with compatibility or release gates still open. |
| Released | Immutable version and published artifact are available. |

A green CI badge, a documented workflow, or a generated plan does not independently prove production readiness.


## Interactive examples

| Example | What it demonstrates |
|---|---|
| [Complete visual report demo](../examples/feature-tour-report.html) | Dashboard, graph engines, adaptive metrics, traceability, filters, and export |
| [Demo input payload](../examples/feature-tour-analysis.json) | Reproducible JSON input for the report generator |
| [Visual report demo guide](visual-report-demo.md) | Inspection and regeneration instructions |
