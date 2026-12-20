# Skills Used — <feature-slug>

Feature: <feature-slug>
Domain: docs, planning, agents

## Skill Activation Rules

- **Active**: installed AND domain matches feature AND referenced in project config
- **Disabled**: installed but not referenced in project config OR domain does not match
- **Recommended**: not installed but domain matches feature (optional install)

## Installed Skills Evaluation

| Skill | Relevance | State | Reason | Project Config Ref |
|-------|-----------|-------|--------|-------------------|
| documentation-writer | 0.90 | active | installed + domain match + config reference | yes |
| writing-for-agents | 0.85 | active | installed + domain match + config reference | yes |
| code-review | 0.80 | active | installed + domain match + config reference | yes |

## Active Skills → Task Mapping

| Skill | Mapped PL-### Tasks |
|-------|---------------------|
| documentation-writer | PL-001, PL-002 |
| writing-for-agents | PL-003 |
| code-review | PL-004 |

## Disabled Skills (installed, not active)

| Skill | Reason |
|-------|--------|
| find-skills | not needed after initial probe |
| web-design-guidelines | domain does not match |

## Summary

- Installed skills scanned: N
- Active: 3
- Disabled: N-3
- Recommended (install optional): 0
