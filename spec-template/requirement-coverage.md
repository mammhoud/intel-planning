# Requirement Coverage — <feature>

> Keep this matrix current during PLAN and EXECUTE. A planned task is not proof of implementation.

| Requirement | Acceptance criteria | Plan tags | Implementation evidence | Test evidence | Status | Gap / follow-up |
|---|---|---|---|---|---|---|
| REQ-001 | Observable pass/fail behavior | PL-001 | Not verified | Not run | gap | Define and implement |

## Status definitions

- **covered**: mapped to acceptance criteria and plan tasks; implementation not yet proven.
- **partial**: some acceptance criteria are implemented or verified, others remain.
- **gap**: no adequate task, implementation or test evidence.
- **blocked**: cannot proceed because of a named dependency or decision.
- **deferred**: explicitly accepted out of scope for this release, with owner/decision.
- **verified**: implementation and acceptance criteria independently checked with recorded evidence.

## Coverage checklist

For each requirement, consider only the applicable dimensions and record N/A with a reason when excluded:

- Functional behavior and alternate/error paths
- Validation, boundaries, duplicate and missing data
- Authorization, tenancy and privacy
- Persistence, consistency, idempotency and concurrency
- Compatibility, migration and rollback
- Performance, observability and failure recovery
- Accessibility and user experience
- Configuration, deployment, operations and documentation

## Close criteria

- Every in-scope REQ has at least one PL tag and measurable acceptance criteria.
- Every verified REQ links to implementation evidence and actual test output.
- No release-blocking gap or blocked requirement is hidden in optional follow-ups.
- Deferred requirements include explicit rationale and owner/decision.
- Residual risks and follow-ups have priority, owner, trigger and acceptance condition.
