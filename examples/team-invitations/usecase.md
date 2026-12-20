# Use Case: Team Invitations

- **Feature:** `team-invitations`
- **Name:** Team Invitations
- **Profile:** `standard`
- **State:** `approved`

## Actors

- Workspace owner (sends invitations)
- Invitee (receives and accepts)
- Platform (validates tokens, enforces expiry)

## Goal

Allow workspace owners to invite teammates by email, with token-based,
expiring invitation links, a documented flow, and test coverage.

## Preconditions

- Root AGENTS.md read
- Backend and frontend product boundaries known
- Skills probed via `scripts/skills_probe.py`

## Main Flow

1. Owner enters an email and clicks Invite.
2. Platform creates an Invitation record with a unique token and expiry.
3. Invitee opens the link, token is validated, membership is created.
4. Flow is documented in guides and reference docs.

## Alternate Flows

- A1: Expired token → show "invitation expired" and allow re-invite.
- A2: Invalid token → reject with 410 and log.
- A3: Duplicate pending invitation → reuse the existing token.

## Out of Scope

- SSO-based onboarding
- Bulk CSV invitations
- Billing seat changes

## Design

### Interaction State Matrix

| State | Trigger | Next State | Action |
|-------|---------|------------|--------|
| none | owner invites | pending | create token |
| pending | invitee opens link | accepted | validate token, create member |
| pending | expiry passes | expired | reject, allow re-invite |
| accepted | — | — | terminal |

### Contract Decisions

- Tokens are single-use and expire after 7 days.
- Email + expiry is unique per workspace.
- Invitation UI is a shadcn/ui component in the frontend tree.

## EARS Acceptance Criteria

- [ ] E1: `usecase.md` exists with actors, goal, EARS criteria, design matrix
- [ ] E2: Invitation model exists with email, token, expires_at
- [ ] E3: Invite button component renders and posts to the API
- [ ] E4: Expired tokens are rejected with a clear message
- [ ] E5: Guide and reference docs exist and are linked from the index
- [ ] E6: `lint_plan.py` passes with zero errors

## PL-000 Remarks

- Sample spec used to demonstrate the full artifact set; all files are real.
