# Examples

This directory contains example planning artifacts. Example content demonstrates document shape and status semantics; it is not evidence of a live repository scan or a completed implementation in another project.

| Example | Description |
|---|---|
| `team-invitations/` | Sample spec with use case, analysis, plan, impact, skills, progress, simulation, and follow-ups |

## Artifact structure

```text
<spec-slug>/
├── meta.json
├── usecase.md
├── analysis.md
├── plan.md
├── agent-impact.md
├── docs-impact.md
├── skills-used.md
├── progress.md
├── project-design.md
├── simulation.md
├── requirement-coverage.md
├── followups.md
└── prompts/PL-###.md
```

See [team-invitations/README.md](team-invitations/README.md) for the sample. Use [spec-template/](../spec-template/README.md) for a fresh feature.


## Complete visual report demo

- Rendered report: [feature-tour-report.html](feature-tour-report.html)
- Input payload: [feature-tour-analysis.json](feature-tour-analysis.json)
- Regeneration and feature tour: [visual-report-demo.md](../docs/visual-report-demo.md)

The demo is synthetic and intended to exercise every major report section.
