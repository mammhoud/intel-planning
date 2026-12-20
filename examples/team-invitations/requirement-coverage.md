# Requirement Coverage — team-invitations

> Example fixture only. Replace every illustrative path and test command with evidence from the target repository.

| Requirement | Acceptance criteria | Plan tags | Implementation evidence | Test evidence | Status |
|---|---|---|---|---|---|
| REQ-001 | An authorized project admin can invite a valid email address | PL-002 | `src/invitations/service.py` (illustrative) | `pytest tests/test_invitation_service.py` (illustrative) | covered |
| REQ-002 | Duplicate pending invitations are handled idempotently | PL-003 | Not verified | Not run | gap |
| REQ-003 | Expired or revoked invitation tokens cannot be accepted | PL-004 | Not verified | Not run | gap |
| REQ-004 | Invitation actions are auditable without exposing token secrets | PL-005 | Not verified | Not run | gap |

## Close gate

This example is intentionally not marked done. Planned paths and example test commands are not proof. Move a requirement to `verified` only after confirming the real implementation and recording the actual test result.

## Status legend

- `covered`: planned and mapped; not proof of implementation.
- `partial`: some acceptance criteria are verified, others remain.
- `gap`: implementation or evidence is missing.
- `blocked`: a named dependency prevents verification.
- `deferred`: explicitly excluded from this release with owner and rationale.
- `verified`: all acceptance criteria passed with implementation and test evidence.
