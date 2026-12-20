# Execution Tracking

Track plan task completion, tag coverage, and gate status across all active specs.

## Status Report Format

```markdown
# Execution Status — <date>

## Specs Overview

| Spec | State | Tags | Done | Gates |
|------|-------|------|------|-------|
| docs-reorganization | designed | PL-001..PL-030 | 0/30 | G1-G4 |

## Tag Coverage

| Tag | Spec | Status | Last Verified |
|-----|------|--------|---------------|
| PL-001 | docs-reorganization | in-progress | 2026-12-20 |

## Gate Summary

| Gate | Specs Passing | Specs Failing |
|------|---------------|---------------|
| G1 usecase approved | 1 | 0 |
| G2 plan linted | 0 | 1 |
| G3 agent impact | 0 | 1 |
| G4 docs impact | 0 | 1 |

## Next Actions

- Run lint_plan.py on docs-reorganization spec
- Complete G2-G4 gates
- Begin EXECUTE on PL-001
```

## Tracking Commands

```bash
# Show all specs and their states
python3 scripts/intel-plan.py status --repo-root <repo>

# Run a specific mode
python3 scripts/intel-plan.py run-mode --spec <spec-dir> --mode PLAN
```