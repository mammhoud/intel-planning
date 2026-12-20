# Spec Integration

How intel-planning integrates with spec-plan-docs.

## Integration Points

| intel-planning | spec-plan-docs | Purpose |
|----------------|----------------|---------|
| INTAKE | ANALYZE | Create feature brief → analysis |
| PLAN | PLAN | Produce plan.md + progress.md |
| DESIGN | DESIGN | Produce project-design.md + simulation.md |
| EXECUTE | EXECUTE | Implement tasks, update progress.md |
| DOCUMENT | DOCUMENT | Refactor docs per docs-impact.md |
| FOLLOWUP | FOLLOWUP | Record follow-ups |
| CLOSE | CLOSE | Learning log, archive |

## Delegation

intel-planning does not re-implement spec-plan-docs. It delegates to spec-plan-docs scripts:

```bash
python3 <spec-plan-docs>/scripts/discover.py
python3 <spec-plan-docs>/scripts/skills_probe.py
python3 <spec-plan-docs>/scripts/tags.py next -n 12
python3 <spec-plan-docs>/scripts/lint_plan.py <spec-dir>
python3 <spec-plan-docs>/scripts/project_design.py <spec-dir>
```

## Skill Registration

Both skills must be registered in `.skill-lock.json`:
- `spec-plan-docs` — local, sourceType: local
- `intel-planning` — local, sourceType: local