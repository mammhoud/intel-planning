# Intel Planning documentation

**Documentation set:** 0.3.0 · **Status:** beta / validation in progress

This index is the entry point for developers, agent authors, reviewers, and maintainers.

## 1. Start here

| # | Document | Audience | Outcome |
|---:|---|---|---|
| 01 | [Product overview](01-product-overview.md) | Everyone | Understand scope, architecture, and guarantees |
| 02 | [OpenCode installation](02-opencode-installation.md) | OpenCode users | Install the native skill/plugin |
| 03 | [Plugin and agent integration](03-opencode-plugin.md) | Agent/plugin developers | Understand commands, lifecycle, and safety |
| 04 | [KPIs and measurement](04-kpis-and-benchmarks.md) | Maintainers, teams | Measure efficiency without sacrificing quality |
| 05 | [Ponytail-inspired engineering](05-ponytail-principles.md) | Agent authors | Apply minimum-sufficient implementation principles |
| 06 | [Security and privacy](06-security-and-privacy.md) | Reviewers, operators | Understand trust boundaries |
| 07 | [Release readiness](07-release-readiness.md) | Maintainers | Build, test, package, and publish responsibly |
| 08 | [Troubleshooting](08-troubleshooting.md) | Users | Diagnose common setup failures |

## 2. Product surfaces

| Surface | Location | Distribution |
|---|---|---|
| Canonical agent skill | `SKILL.md` | Copy/skills directory |
| OpenCode V2 adapter | `packages/opencode-plugin/` | OpenCode plugin package |
| Local OpenCode entrypoint | `.opencode/plugins/intel-planning/` | Repository-local development |
| Python library and CLI | `src/intel_planning/` | Python package |
| Spec templates | `spec-template/` | Copy into target project |
| Planning scripts | `scripts/` | Run locally with Python |

## 3. Visual guide

![OpenCode plugin conceptual mockup](assets/01-opencode-plugin.svg)

![Planning KPI scorecard mockup](assets/02-kpi-scorecard.svg)

![Delivery lifecycle](assets/03-delivery-lifecycle.svg)

> These are authored documentation mockups and diagrams, not screenshots captured from a running OpenCode instance. Runtime screenshots must be captured from a tested installation before being labelled as such.

## 4. Support and compatibility

- Python library: Python 3.10+.
- OpenCode adapter: OpenCode V2 plugin API, currently developed against `@opencode/plugin 2.6.3`.
- OpenCode V1 is not supported by this adapter. V1 and V2 plugin APIs are not interchangeable.
- Other agents can consume the canonical `SKILL.md` using their native skill mechanism. Host-specific packaging is not implied unless documented and tested.

## 5. Status vocabulary

- **Implemented:** source exists.
- **Tested:** an automated or manual test was run and its result recorded.
- **Verified:** acceptance criteria passed with evidence.
- **Beta:** usable for evaluation; compatibility and release gates remain.
- **Released:** immutable version/tag and published artifact are available.

Do not infer a higher status from a README, a green badge, or a planned task.
