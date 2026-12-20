# Skills Used — team-invitations

> Example fixture only. The entries below demonstrate the report format; they are not evidence of the current machine's installed skills.

Feature: Team Invitations
Domain: docs, planning, agents

## Evaluation contract

A skill is active only when it is installed, relevant to the feature, and referenced by project configuration. A name/domain score is a discovery heuristic, not a quality rating. A keyword candidate is not a verified installable package.

## Installed skill evaluation

| Skill | Relevance | State | Evidence | Config reference |
|---|---:|---|---|---|
| documentation-writer | 0.90 | active | name matches docs capability | skills-lock.json |
| writing-for-agents | 0.85 | active | name matches agent-instruction work | opencode.json |
| code-review | 0.80 | active | name matches review task | skills-lock.json |
| find-skills | 0.60 | disabled | installed but not referenced by project config | none |
| web-design-guidelines | 0.00 | disabled | no relevant name/domain match | none |

## Active skills → task mapping

| Skill | Mapped tasks | Why used |
|---|---|---|
| documentation-writer | PL-001, PL-005 | author and validate user/reference documentation |
| writing-for-agents | PL-004 | maintain agent scope instructions |
| code-review | PL-002, PL-003, PL-006 | review security-sensitive implementation and tests |

## Capability gaps

- API/backend implementation skill: not established by this fixture; inspect actual installed skills before recommending one.
- Security testing: require explicit test coverage even if no dedicated skill is installed.
- Do not install anything automatically. Verify the package owner/repository and exact skill identifier first.

## Cost controls

- Probe installed skill metadata once per planning run.
- Read full skill instructions only for the selected skills.
- Activate no more than the capabilities needed by the task; do not load every installed skill into the prompt.
- Record actual counts from the environment rather than copying example numbers.

## Summary

- This is a format fixture, not a live scan.
- Active: 3 illustrative entries.
- Disabled: 2 illustrative entries.
- Runtime skill count and package recommendations: not asserted.
