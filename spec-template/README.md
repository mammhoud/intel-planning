# Intel Planning — Spec Template

Copy this directory to `docs/plans/specs/<feature-slug>/` to start a new spec.

## 1. Files

| File | Purpose |
|------|---------|
| `meta.json` | State, gates, tag range, engine |
| `usecase.md` | Actors, goal, EARS criteria, design matrix |
| `analysis.md` | Footprint, constraints, risks, decisions |
| `plan.md` | Phases, PL-### tasks, tag map, gates |
| `agent-impact.md` | Before/After AGENTS.md scopes |
| `docs-impact.md` | Doc trace table |
| `skills-used.md` | Active/disabled/discovery candidates with evidence |\n| `requirement-coverage.md` | REQ → acceptance → PL → code/test evidence |
| `progress.md` | Added/Not Added per PL-### tag |
| `project-design.md` | Planned vs implemented simulation |
| `simulation.md` | Code execution traces |
| `followups.md` | Leaf-task follow-up register |
| `prompts/PL-###.md` | Component hand-off prompts |

## 2. Quick start

```bash
# 1. Copy template
cp -r spec-template/ docs/plans/specs/my-feature

# 2. Edit meta.json with your feature name and state

# 3. Write usecase.md with actors, goal, EARS criteria

# 4. Run discovery
python scripts/discover.py --repo-root .

# 5. Probe skills
python scripts/skills_probe.py --feature my-feature --domain docs,planning

# 6. Allocate tags
python scripts/tags.py next -n 12 --spec docs/plans/specs/my-feature

# 7. Write plan.md with PL-### tasks

# 8. Lint
python scripts/lint_plan.py docs/plans/specs/my-feature

# 9. Approve and execute
```

## 3. meta.json template

```json
{
  "feature": "<slug>",
  "name": "<human-readable name>",
  "state": "draft",
  "profile": "standard",
  "engine": "skill-discovery",
  "skills": [],
  "tags": { "first": "PL-001", "last": "PL-0NN" },
  "gates": {
    "G1_usecase_approved": false,
    "G2_plan_linted": false,
    "G3_agent_impact": false,
    "G4_docs_impact": false,
    "G5_tasks_verified": false,
    "G6_progress_current": false,
    "G7_project_design": false,
    "G8_docs_refactored": false,
    "G9_leaf_followups": false,
    "G10_learning_log": false
  },
  "history": [],
  "created": "<ISO-8601 timestamp>",
  "updated": "<ISO-8601 timestamp>"
}
```


## 4. Quality gate

Before implementation, lint the plan and obtain approval. During execution, update progress and requirement coverage with actual evidence. A task is not verified by being present in this template.
