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
Paths: AGENTS.md (root) (new)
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
