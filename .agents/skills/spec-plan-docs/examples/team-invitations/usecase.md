# Use Case: Team invitations

- Feature: `team-invitations`
- Status: approved
- Profile: standard
- Actors: Team admin (primary); invited person (secondary, out of this feature's UI); API (system)
- Goal: An admin invites a person by email with a role, and sees immediately whether the
  invitation was sent, rejected, or already pending.
- Preconditions: Admin is signed in and has the `team.manage` permission; `TeamPage` renders.
- Main flow:
  1. Admin opens `TeamPage` and presses **Invite member**.
  2. `InviteDialog` opens with an email field and a role select (default `member`).
  3. Admin enters a valid email and presses **Send invite**.
  4. The dialog shows the *submitting* state; `invite(email, role)` is called once.
  5. On success the dialog shows *success*, closes after confirmation, and `TeamPage` refreshes.
- Alternate flows:
  - A1 invalid email: the dialog stays open in *validation-error*; no API call.
  - A2 duplicate invitation: API returns `status: "duplicate"`; dialog shows *duplicate*.
  - A3 network or server failure: dialog shows *failed* with **Retry**; the entered values are kept.
  - A4 admin cancels or presses Escape: no API call; focus returns to **Invite member**.
- Out of scope: Accepting the invitation, email template design, bulk invite, revoking invitations.

## Design (state: approved)

Interaction state matrix for `InviteDialog`. Every state is reachable by a test (see PL-039).

| State | Entered when | Shows | Allowed actions |
|---|---|---|---|
| `idle` | Dialog opens | Empty email, role `member` | Type, change role, cancel |
| `validation-error` | Submit with invalid email | Inline message under the field | Edit, cancel |
| `submitting` | Valid submit | Disabled fields, spinner on button | None (button disabled) |
| `success` | API `status: "sent"` | Confirmation text | Close |
| `duplicate` | API `status: "duplicate"` | "Already invited" notice | Edit email, cancel |
| `failed` | API error or timeout | Error text, entered values kept | Retry, cancel |

Contract (decided in PL-000 below): `invite(email, role)` resolves to
`{ status: "sent" | "duplicate", email, role }` and rejects with `Error` on transport failure.

## Acceptance criteria

- WHEN the admin presses **Invite member** THE SYSTEM SHALL open `InviteDialog` in the `idle` state.
- WHEN the admin submits an email that fails validation THE SYSTEM SHALL show `validation-error` AND SHALL NOT call `invite`.
- WHEN the admin submits a valid email THE SYSTEM SHALL call `invite(email, role)` exactly once AND SHALL show `submitting`.
- WHEN `invite` resolves with `status: "sent"` THE SYSTEM SHALL show `success` AND SHALL refresh the member list.
- WHEN `invite` resolves with `status: "duplicate"` THE SYSTEM SHALL show `duplicate` AND SHALL NOT refresh the member list.
- WHEN `invite` rejects THE SYSTEM SHALL show `failed` AND SHALL keep the entered email and role.
- WHEN the dialog closes by any route THE SYSTEM SHALL return focus to the **Invite member** button.

## Plan-level remarks

- PL-000: Contract change is additive: `invite` keeps its name and arguments and gains a typed result.
- PL-000: No new dependencies; reuse the styling already used by `TeamPage`.
- PL-000: Risk: `TeamPage` is imported by `TeamPage.test.tsx`; keep its exports stable.
- PL-000: Graph analysis (engine `graphify`, graph built at HEAD) found one caller of `invite`
  (`inviteFromPage` in `TeamPage.tsx`) and no importers outside the team feature.
