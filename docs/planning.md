# Planning alternatives

## Purpose

When multiple viable strategies exist for a feature or task, compare them explicitly before committing to one. This document defines the comparison framework, weighting defaults, and decision rules for intel-planning workflows.

## When to apply

Compare options whenever:
- A feature has two or more plausible implementations.
- The choice affects scope, effort, risk, dependencies, or timeline.
- A task involves security-sensitive code, migrations, or architecture changes.

## Option format

Every option needs a stable ID and a complete record:

| Field | Purpose |
|---|---|
| ID | Stable short identifier (e.g., `OPT-001`) |
| Name | Human-readable option title |
| Description | What this option would implement |
| Effort | Story points or person-days (normalized) |
| Cost | Infrastructure, licensing, operational cost |
| Risk | Likelihood and impact of failure |
| Dependencies | External packages, services, or teams required |
| Benefits | What this option enables or avoids |
| Assumptions | Conditions assumed true |
| Constraints | Hard limits this option faces |

## Default score weights

| Factor | Weight |
|---|---|
| Benefits | 40% |
| Risk (inverted) | 25% |
| Effort (inverted) | 15% |
| Cost (inverted) | 10% |
| Dependencies (inverted) | 10% |

These defaults are illustrative. Adjust weights per-project and document the rationale.

## Scoring method

1. Normalize each factor against the candidate set (best = 100, worst = 0).
2. Apply weights and sum for a composite score.
3. The highest-scoring option is the recommendation, subject to risk vetoes.

## Decision rules

A recommendation must:
- State the winner explicitly.
- Explain the trade-offs.
- Explain why alternatives ranked lower.
- State what new evidence could change the decision.

**Risk veto:** Any option with a severe security, data-loss, or accessibility risk is excluded regardless of score — do not let an aggregate score conceal a severe risk.

## Worked example

| ID | Option | Benefits | Risk | Effort | Cost | Deps | Score |
|---|---|---|---|---|---|---|---|
| OPT-001 | Incremental refactor | High immediate value | Low | Low | Low | None | 82 |
| OPT-002 | Full rewrite | Long-term maintainability | High | High | High | Framework migration | 51 |

**Recommendation:** OPT-001 (incremental refactor). Higher benefit-to-effort ratio, lower risk, no migration dependencies. OPT-002 deferred until framework migration is independently justified.

**New evidence that could change the decision:** A framework end-of-life announcement, security vulnerability in current dependencies, or demonstrated maintainer bandwidth for a rewrite.

## Non-negotiables

- Always compare at least two options when a meaningful choice exists.
- Never skip risk assessment because an option scores well on effort/cost.
- Record assumptions and constraints; they are part of the decision, not afterthoughts.
