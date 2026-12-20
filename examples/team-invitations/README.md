# Example Spec — team-invitations

A complete, lint-clean sample for spec-plan-docs.

## meta.json

```json
{
  "feature": "team-invitations",
  "name": "Team Invitations",
  "state": "approved",
  "profile": "standard",
  "engine": "skill-discovery",
  "skills": ["documentation-writer", "writing-for-agents", "code-review"],
  "tags": { "first": "PL-001", "last": "PL-006" },
  "gates": {
    "G1_usecase_approved": true,
    "G2_plan_linted": true,
    "G3_agent_impact": true,
    "G4_docs_impact": true,
    "G5_tasks_verified": false,
    "G6_progress_current": false,
    "G7_project_design": false,
    "G8_docs_refactored": false,
    "G9_leaf_followups": false,
    "G10_learning_log": false
  },
  "history": [
    { "state": "draft", "at": "2026-12-20T09:00:00Z", "by": "agent", "note": "initial intake" },
    { "state": "designed", "at": "2026-12-20T09:30:00Z", "by": "agent", "note": "usecase approved at G1" },
    { "state": "approved", "at": "2026-12-20T10:00:00Z", "by": "developer", "note": "plan linted and approved at G2-G4" }
  ],
  "created": "2026-12-20T09:00:00Z",
  "updated": "2026-12-20T10:00:00Z"
}
```

## skills-used.md

```markdown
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
```

## progress.md

```markdown
# Progress — team-invitations

> Tracks Added / Not Added per PL-### tag. Updated at the end of every EXECUTE task.

| Tag | Status | Added | Not Added | Evidence | Last Verified |
|-----|--------|-------|-----------|----------|---------------|
| PL-001 | in-progress | `docs/guides/invitations.md` | — | `rg "invitation" docs/guides/` | 2026-12-20 |
| PL-002 | not-started | — | `backend/apps/invitations/models.py` | — | — |
| PL-003 | not-started | — | `frontend/src/components/InviteButton.astro` | — | — |
| PL-004 | not-started | — | `AGENTS.md` scope update | — | — |
| PL-005 | not-started | — | `docs/documentation/invitations.md` | — | — |
| PL-006 | not-started | — | test suite | — | — |
```

## plan.md (abbreviated)

```markdown
# Plan — team-invitations

## Meta

- Feature: team-invitations
- Tags: PL-001 .. PL-006
- Engine: skill-discovery
- Active skills: documentation-writer, writing-for-agents, code-review

## Phases

| Phase | Purpose | Tags |
|-------|---------|------|
| P0 | Research, agent impact and path guards | PL-001 |
| P1 | Core contract or data change | PL-002, PL-003 |
| P2 | Implementation and integration | PL-004 |
| P3 | Verification and tests | PL-005 |
| P4 | Documentation refactor and close | PL-006 |

## Tasks

### PL-001
Feature: team-invitations
Phase: P0
Tags: PL-001
Depends on: —
Paths: docs/guides/invitations.md (new)
Scope: Create the invitations how-to guide
Change: Write docs/guides/invitations.md with setup steps and examples
Sample: See references/doc-template.md
Verify: `rg "invitation" docs/guides/invitations.md`
Remarks: New doc, no existing references
Comments: Owned by documentation-writer
Suggest: Add to docs index
Enhancement: Add Arabic block
Follow-up: Review after 2 weeks

### PL-002
Feature: team-invitations
Phase: P1
Tags: PL-002
Depends on: PL-001
Paths: backend/apps/invitations/models.py (new)
Scope: Add Invitation model
Change: Create model with email, token, expires_at fields
Sample: class Invitation(models.Model): ...
Verify: `cd backend && python manage.py makemigrations --check`
Remarks: New model, migration needed
Comments: Owned by backend
Suggest: Add index on email
Enhancement: Add unique constraint on email+expires_at
Follow-up: Write migration test

### PL-003
Feature: team-invitations
Phase: P1
Tags: PL-003
Depends on: PL-002
Paths: frontend/src/components/InviteButton.astro (new)
Scope: Add invite button component
Change: Create shadcn/ui-based InviteButton
Sample: <InviteButton email="user@example.com" />
Verify: `pnpm check` and vitest
Remarks: New component
Comments: Owned by frontend
Suggest: Add loading state
Enhancement: Add animation on click
Follow-up: Accessibility audit

### PL-004
Feature: team-invitations
Phase: P2
Tags: PL-004
Depends on: PL-002, PL-003
Paths: AGENTS.md (root)
Scope: Update AGENTS.md scope for invitations
Change: Add invitations to product boundaries table
Sample: See root AGENTS.md product table
Verify: `rg "invitations" AGENTS.md`
Remarks: Updates agent instruction scope
Comments: Owned by workspace
Suggest: None
Enhancement: None
Follow-up: Re-read AGENTS.md after edit

### PL-005
Feature: team-invitations
Phase: P3
Tags: PL-005
Depends on: PL-004
Paths: docs/documentation/invitations.md (new)
Scope: Publish invitations reference doc
Change: Create canonical reference page per doc-template.md
Sample: See references/doc-template.md
Verify: `make -C docs check`
Remarks: Canonical doc, linked from index
Comments: Owned by docs
Suggest: Add to sidebars.js
Enhancement: Add mermaid flow diagram
Follow-up: Link from feature-tracking

### PL-006
Feature: team-invitations
Phase: P4
Tags: PL-006
Depends on: PL-005
Paths: docs/plans/specs/team-invitations/followups.md (new)
Scope: Record leaf-task follow-ups
Change: Write followups.md for PL-002, PL-003 leaf tasks
Sample: See references/progress-tracking.md
Verify: `rg "Follow-up" followups.md`
Remarks: Leaf tasks have follow-up decisions
Comments: Owned by QA
Suggest: Schedule follow-up review
Enhancement: None
Follow-up: Review follow-ups at next sprint
```

## docs-impact.md

```markdown
# Docs Impact — team-invitations

| Tag | Change | Existing doc | Action | Owner |
|-----|--------|--------------|--------|-------|
| PL-001 | Create invitations how-to guide | docs/guides/invitations.md | create (new) | documentation-writer |
| PL-005 | Publish invitations reference doc | docs/documentation/invitations.md | create (new) | docs |
| PL-004 | Update AGENTS.md product boundaries | AGENTS.md (root) | enhance in place | workspace |
```

## agent-impact.md

```markdown
# Agent Impact — team-invitations

## Before

- Root AGENTS.md governs repo-wide conventions
- No AGENTS.md scope mentions invitations
- Skills: documentation-writer, writing-for-agents, code-review active

## After

- Root AGENTS.md product boundaries table includes invitations
- AGENTS.md scope updated for backend/apps/invitations/ and frontend/src/components/
- skills-used.md maps 3 active skills to PL-001..PL-006
- No agent IDs changed; no instruction globs stale
```

## _learning-log.md (partial)

```markdown
## 2026-12-20 - team-invitations

- Profile: standard
- Engine: skill-discovery
- Skills used: documentation-writer, writing-for-agents, code-review
- What worked: skill discovery correctly identified 3 active skills
- What failed: none
- Next time: allocate a few extra tags up front
- Proposed skill patch: none
```