# Visual reports and graph intelligence

## Overview

Intel Planning turns an analysis payload into one portable HTML report. It
contains a dashboard, task and requirement registers, risk and finding
registers, evidence and decision logs, graph analytics, and analysis metadata.
CSS, JavaScript, and report data are embedded in the generated file.

## Graph engines

Five specialized views operate on one typed graph:

- **Dependency:** topological order, layers, cycle detection, critical path.
- **Impact:** in/out degree, downstream reach, and centrality ranking.
- **Execution:** task-state and delivery sequencing relationships.
- **Risk:** risk-bearing nodes and risk-related relationships.
- **Evidence:** traceability links between tasks and proof.

The graph engine validates unique node IDs, edge endpoints, and non-negative
weights. Cyclic graphs are reported as invalid for critical-path calculations;
the report never fabricates a path for cyclic input.

## Input contract

Use a JSON object with optional project, summary, tasks, requirements, risks,
findings, evidence, decisions, specs, selection, focus, lenses, metrics, nodes,
and edges fields. Explicit graph nodes and edges take precedence. Otherwise
task records become graph nodes and depends_on values become dependency edges.

## CLI

Generate a report from a JSON analysis payload:

    intel-planning report --input analysis.json --output reports/analysis.html

Generate a portfolio report from discovered spec folders:

    intel-planning report --repo-root . --output reports/portfolio.html

Disable optional CDN enhancements for a fully offline report:

    intel-planning report --input analysis.json --output reports/offline.html --no-cdn

A custom HTML template can be supplied with --template. It uses the
__REPORT_TITLE__, __REPORT_DATA__, and __CDN_ENABLED__ placeholders. The default
template includes local SVG graph rendering, filtering, theme toggle, JSON
export, and print styles. CDN assets are optional enhancements only.

## Reproducibility and safety

Metrics are computed from supplied records and deterministic graph algorithms.
Missing fields are shown as unavailable or zero, not guessed. Input values are
escaped in the UI and serialized data escapes script-closing sequences. The
report does not fetch project source code or execute actions. Reports may
contain sensitive project metadata; store and share them accordingly.


## Adaptive learning dashboard integration

When a repository contains `.intel-planning/adaptive-learning.jsonl`, the
portfolio report loads and validates the ledger through the Adaptive Planning
Controller. It adds reviewed selection accuracy, Focus/Lens metrics, workflow
accuracy, rework rate, average rework, recurring selection patterns, and ledger
integrity to the dashboard. An invalid ledger is surfaced as a critical report
finding; it is never silently treated as empty or healthy. See
[Adaptive Planning Controller](adaptive-learning-execution.md).

## Design system and offline behavior

The default report uses a lightweight token-based component system with
responsive cards, tables, filters, status pills, navigation, and print styles.
It deliberately avoids requiring a React build or runtime. When CDN assets are
enabled, the report loads Tailwind Browser v4, daisyUI v5 CSS and themes, Inter
typography, and Chart.js. daisyUI is used for semantic badges and filter
controls; the report retains its own local layout and interaction logic.
daisyUI documents a direct CDN stylesheet workflow for plain HTML and server
rendered applications. FlyonUI was evaluated but is not selected for this
single-file CDN mode: its official setup requires an npm/Tailwind plugin build
and explicitly states that it does not provide CDN support. With --no-cdn,
all external assets are omitted and local HTML/CSS/SVG rendering remains
available. The Tailwind Browser CDN is intended for development/prototyping;
production deployments should prefer a compiled, pinned stylesheet bundle.
