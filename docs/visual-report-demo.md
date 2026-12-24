# Visual report demo and feature tour

This committed preview is generated from the same HTML template used by the intel-planning report command.

## Interactive preview

- [Open the complete interactive HTML report](../examples/feature-tour-report.html)
- [Inspect the JSON input payload](../examples/feature-tour-analysis.json)

The report demonstrates executive KPIs, task status distribution, delivery health, adaptive-learning metrics and ledger integrity, false-positive/false-negative patterns, dependency graph and critical path, impact ranking, all five graph engines, optimization signals, searchable and filterable tasks, requirement traceability, risk and finding registers, evidence and decision logs, spec portfolio, metadata, theme switching, JSON export, and print/PDF styles.

## Browser preview

For a rendered browser view, use the [HTML Preview service](https://htmlpreview.github.io/?https://github.com/mammhoud/intel-planning/blob/main/examples/feature-tour-report.html). It fetches the public GitHub HTML through a third-party CORS proxy. Use this only for this public synthetic demo; do not enter secrets or private data into the preview origin. The [repository HTML file](../examples/feature-tour-report.html) remains the canonical artifact.

## Data integrity of this example

Every task, requirement, risk, evidence record, adaptive metric, and graph edge is synthetic demonstration data. It is not a benchmark, production accuracy claim, or real learning-ledger record. The commit in metadata identifies the repository baseline only.

## Regenerate

From the repository root, install the package and run:

    python -m pip install -e ".[dev]"
    intel-planning report --input examples/feature-tour-analysis.json --output examples/feature-tour-report.html

For offline output:

    intel-planning report --input examples/feature-tour-analysis.json --output examples/feature-tour-report-offline.html --no-cdn

Core tables, filters, local SVG graph, theme control, and JSON export are local. CDN assets are optional enhancements. Tailwind Browser CDN is for development/prototyping; production should use a pinned compiled stylesheet.

## Input sections

- project and summary: report identity and context.
- tasks: status, priority, risk, owner, estimate, and dependencies.
- requirements: acceptance criteria with task/evidence traceability.
- risks, findings, evidence, decisions: assurance registers.
- specs: portfolio progress and quality gates.
- selection, focus, lenses: planning context.
- adaptive: reviewed metrics, integrity status, and recurring patterns.
- graph.nodes and graph.edges: typed graph input; the generator computes analysis.

See [visual reports and graph intelligence](visual-reports-and-graph-intelligence.md) and [adaptive learning and execution](adaptive-learning-execution.md) for API and safety boundaries.
