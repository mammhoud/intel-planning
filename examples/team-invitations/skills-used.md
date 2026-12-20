# Skills Used — team-invitations

Feature: Team Invitations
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
| find-skills | 0.60 | disabled | installed but weak domain match | no |
| web-design-guidelines | 0.40 | disabled | installed but domain does not match feature | no |

## Active Skills → Task Mapping

| Skill | Mapped PL-### Tasks |
|-------|---------------------|
| documentation-writer | PL-001, PL-002, PL-003 |
| writing-for-agents | PL-004, PL-005 |
| code-review | PL-006 |

## Summary

- Installed skills scanned: 156
- Active: 3
- Disabled: 153
- Recommended (install optional): 0
