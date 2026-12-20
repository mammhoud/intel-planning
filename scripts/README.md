# Scripts

All scripts use Python's standard library unless noted. Use explicit repository roots and feature/spec paths. Review `--help` before automation.

| Script | Purpose | Mutates |
|---|---|---|
| `intel-plan.py` | Orchestrate intake/status and delegate planning modes | Spec artifacts only, by mode |
| `discover.py` | Discover docs root, instruction files, skills, and git state | No |
| `skills_probe.py` | Bounded installed-skill metadata probe and relevance report | Output report only |
| `tags.py` | Allocate collision-free PL task tags | Tag registry/spec metadata |
| `lint_plan.py` | Validate tags, required fields, paths, orphan tasks, and leaf tasks | No |
| `project_design.py` | Generate project-design and simulation artifacts | Output artifacts |
| `_common.py` | Shared constants and bounded discovery helpers | No |

## Safety and cost conventions

- No script installs skills or dependencies automatically.
- Skill discovery reads a bounded metadata window; full skill instructions are loaded only when needed.
- Never treat keyword relevance as a quality score or package identity.
- Review git status before and after any script that writes artifacts.
- Run focused tests after changing script behavior.

See [04. KPIs](../docs/04-kpis-and-benchmarks.md) for measurement and [06. Security](../docs/06-security-and-privacy.md) for trust boundaries.
