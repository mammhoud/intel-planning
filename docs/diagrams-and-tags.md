# Diagrams and tags

Use stable IDs such as IP-001. Never reuse an ID for a different task. Every dependency must reference a known task.

| Tag | Meaning |
|---|---|
| P0 | Critical blocker or security issue |
| P1 | High priority |
| P2 | Normal priority |
| P3 | Optional improvement |
| TODO | Not started |
| DOING | In progress |
| BLOCKED | Waiting on a dependency or decision |
| DONE | Verified complete |
| RISK-HIGH | High impact or likelihood |
| RISK-MED | Moderate risk |
| RISK-LOW | Low risk |

Example decision path:

```mermaid
flowchart TD
 A[Discovery] --> B{Approved?}
 B -->|Yes| C[Implementation]
 B -->|No| D[Revise options]
 C --> E[Verification]
 E --> F[Release]
```

Example Gantt:

```mermaid
gantt
 title Delivery plan
 dateFormat YYYY-MM-DD
 section Discovery
 Audit :a1, 2026-12-21, 2d
 section Delivery
 Build :a2, after a1, 5d
 Verify :a3, after a2, 2d
```

Remarks beside decisions should state context, rationale, assumptions, and invalidating evidence.
