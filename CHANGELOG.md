# Changelog

## Unreleased\n\n### Deprecation-aware planning and delegation\n- Added source-date-aware lifecycle states and cross-plan reconciliation for deprecated, sunset, removed and superseded work.\n- Added task metadata guidance that preserves execution status, stable PL IDs, history and replacement dependencies.\n- Added a project environment lens for manifests, lockfiles, runtimes, workspace boundaries, scoped instructions, CI, tests and deployment evidence.\n- Added role catalogue, L1-L4 competency profiles, file-family ownership/reviewer matrix and safe delegation contracts.\n- Added bounded coding hand-off prompts using minimum-sufficient, Ponytail-inspired engineering principles without assuming a runtime/API or weakening verification.\n- Updated canonical and bundled skill documentation, plan templates, discovery guidance, README and documentation index.

## 0.4.0 - 2026-12-21

### Self-update command
- Added `intel-planning update` command: fetches the latest from the configured GitHub remote, fast-forwards the local branch when it is strictly behind and non-divergent, refuses on diverged history, and reinstalls the package so the console script reflects the latest code.
- Added `--skill-dir` and `--repo` options; defaults to the editable install location and `origin`.
- Added regression tests for up-to-date, fast-forward, and diverged update scenarios.

### Automatic planning intelligence and visual refresh
- Added deterministic selection of workflows, risk, scope, planning/tasking/prompt profiles, lenses and classification tags from supplied evidence.
- Added confidence, per-attribute evidence, conservative fallbacks, mandatory safety lenses and review gates.
- Added regression tests for ambiguous requests, migration precedence, parallel-task evidence and non-bypassable critical-risk profiles.
- Added an automatic-selection guide and original SVG visuals for the selection pipeline and estimated improvement-scope distribution.
- Repaired Python package exports, documentation formatting and canonical/bundled skill synchronization.

### Deprecation-aware planning and delegation
- Added source-date-aware lifecycle states and cross-plan reconciliation for deprecated, sunset, removed and superseded work.
- Added task metadata guidance that preserves execution status, stable PL IDs, history and replacement dependencies.
- Added a project environment lens for manifests, lockfiles, runtimes, workspace boundaries, scoped instructions, CI, tests and deployment evidence.
- Added role catalogue, L1-L4 competency profiles, file-family ownership/reviewer matrix and safe delegation contracts.
- Added bounded coding hand-off prompts using minimum-sufficient, Ponytail-inspired engineering principles without assuming a runtime/API or weakening verification.
- Updated canonical and bundled skill documentation, plan templates, discovery guidance, README and documentation index.

### Configurable result refinement
- Added `ResultTuner` and `tune_markdown` with minimal, standard, and strict profiles for deterministic Markdown cleanup and structural quality findings.
- Added a `tune` CLI command that preserves the original artifact by writing a `.tuned.md` sibling by default and can emit a JSON report.
- Added tests for formatting normalization, duplicate bullets, missing required headings, unresolved placeholders, and profile validation.
- Integrated the refinement pass into the portable skill, OpenCode prompts, README, and cost-efficient planning guide.

### Evidence-backed analysis and planning profiles
- Added SHA-256 evidence manifests for selected source files, with bounded-memory hashing, safe repository-relative path checks, and verification that detects missing or changed files.
- Added hash-chained project decision memory linked directly to evidence-manifest and source-file digests, including stale-evidence verification.
- Added five planning profiles (micro, quick, standard, deep, critical) and four tasking profiles (atomic, sequential, parallel, gated), plus transparent rules-based recommendations.
- Added package-native CLI commands for profile listing and evidence snapshot/verification.
- Expanded README and skill guidance with end-to-end Quick Plan, evidence freshness, project-memory, and tasking examples.
- Updated OpenCode planning/review prompts to require evidence-aware analysis and stale-evidence checks.
- Added tests for evidence tampering, project-memory linkage, stale source detection, profile selection, and plugin prompt guidance.

### Documentation and product integrity
- Standardized product terminology and installation guidance.
- Added a follow-up roadmap and canonical documentation index.
- Corrected skill discovery CLI documentation and removed the unsupported forecast CLI example.
- Replaced unsupported KPI actuals with Not measured and corrected token-efficiency units.
- Clarified the actual AUTO-mode boundary and the distinction between instruction, script, package, and plugin behavior.
- Made the root skill the canonical source and synchronized the bundled copy.
- Replaced the mislabeled JSON Schema example with a real configuration example and retained the schema separately.

## 0.3.1 - 2026-12-21


### OpenCode V2 integration
- Added a native OpenCode V2 server plugin package with canonical bundled skill registration.
- Added `/intel-plan`, `/intel-review`, and `/intel-status` command adapters.
- Added conservative plugin boundaries: no shell execution, automatic source edits, telemetry, or remote project-data transfer.
- Added adapter prompt tests and TypeScript configuration.

### Documentation and measurement
- Rebuilt README with installation, command, architecture, and verification guidance.
- Added numbered documentation set (00–11), including action logic and follow-up roadmap, KPI definitions, benchmark protocol, security guidance, troubleshooting, and release gates.
- Added original SVG diagrams and conceptual UI/KPI mockups, clearly labelled as illustrative rather than captured runtime screenshots.
- Added Ponytail-inspired minimum-sufficient engineering guidance without copying code or claiming its benchmark results.
- Bumped Python and skill version to 0.3.0.


## 0.2.0

### Merged with intel-plan
- Full OpenCode skill integration (SKILL.md + scripts/) — single canonical repository, no delegate skills.
- Added intel-plan loop modes: INTAKE, ANALYZE, PLAN, DESIGN, EXECUTE, DOCUMENT, FOLLOWUP, CLOSE, REORG-DOCS, MCP-INTEGRATE, AUTO, STATUS
- Added progress tracking (progress.md with Added/Not Added per PL-### tag)
- Added project design simulation (project-design.md + simulation.md)
- Added agent/path impact analysis and docs impact trace tables
- Added completion gates G1-G10
- Added skill activation rules (active/disabled/recommended) via skills_probe.py

### Scripts
- Added scripts: intel-plan.py, discover.py, skills_probe.py, tags.py, lint_plan.py, project_design.py, _common.py
- Added cross-spec tag analysis: cross_spec_tags.py
- Added spec export/import: spec_export.py, spec_import.py

### References & Examples
- Added references: plan-template, usecase-design-state, project-analysis, discovery, skill-discovery, progress-tracking, project-design, doc-template, component-prompt, execution-tracking, spec-integration, mcp-integration, simulation-guide, graphify-integration
- Added examples: team-invitations complete lint-clean sample spec
- Added assets: spec-plan.config.example.json

### Python Package
- Version bumped to 0.2.0
- Added CLI entry point: intel_planning.cli:main
- Added config validation: config.py, config_schema.py
- Added dashboard: dashboard.py (JSON/Markdown/HTML output)
- Added MCP integration: mcp/ (presets, validation, router)
- Added py.typed marker for type hints

### Documentation
- Added docs/versioning.md and docs/publishing.md
- Added docs/mcp.md for MCP presets documentation
- Updated README with full skill documentation and usage examples
- Added .gitignore for Python artifacts

### Testing
- Added comprehensive test suite: test_core.py, test_discovery.py, test_predictive.py, test_tags.py, test_diagrams.py, test_config.py, test_lint_plan.py, test_scripts.py

## 0.1.0
Initial alpha source baseline. Not yet published to a package registry.
