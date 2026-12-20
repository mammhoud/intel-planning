# Scripts

| Script | Purpose |
|--------|---------|
| `_common.py` | Shared constants and discovery helpers |
| `discover.py` | Discover project structure (docs root, AGENTS.md, skills, git status) |
| `skills_probe.py` | Probe installed skills; write skills-used.md with active/disabled/recommended |
| `tags.py` | Allocate collision-free PL-### tags |
| `lint_plan.py` | Lint a spec plan directory (tags, fields, paths, orphans, leaf tasks) |
| `project_design.py` | Generate project-design.md and simulation.md |

All scripts are read-only and use only the Python standard library.