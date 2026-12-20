# Spec Integration

How intel-planning integrates with intel-planning.

## Integration Points

| intel-planning | intel-planning | Purpose |
|----------------|----------------|---------|
| INTAKE | ANALYZE | Create feature brief → analysis |
| PLAN | PLAN | Produce plan.md + progress.md |
| DESIGN | DESIGN | Produce project-design.md + simulation.md |
| EXECUTE | EXECUTE | Implement tasks, update progress.md |
| DOCUMENT | DOCUMENT | Refactor docs per docs-impact.md |
| FOLLOWUP | FOLLOWUP | Record follow-ups |
| CLOSE | CLOSE | Learning log, archive |

## Delegation

intel-planning does not re-implement intel-planning. It delegates to intel-planning scripts:

```bash
python3 <intel-planning>/scripts/discover.py
python3 <intel-planning>/scripts/skills_probe.py
python3 <intel-planning>/scripts/tags.py next -n 12
python3 <intel-planning>/scripts/lint_plan.py <spec-dir>
python3 <intel-planning>/scripts/project_design.py <spec-dir>
```

## Skill Registration

Both skills must be registered in `.skill-lock.json`:
- `intel-planning` — local, sourceType: local
- `intel-planning` — local, sourceType: local