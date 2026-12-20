# 05. Ponytail-inspired engineering principles

## 5.1 Scope

This document describes engineering principles informed by the public Ponytail project. Intel Planning is an independent project. It does not bundle Ponytail, reuse its source code, claim its benchmark results, or imply affiliation.

Reference: [Ponytail repository](https://github.com/DietrichGebert/ponytail) · [Ponytail documentation](https://ponytail.dev/docs).

## 5.2 Principles adopted for planning

1. **Read before designing:** inspect the existing implementation and trace the real execution path before proposing new abstractions.
2. **Stop at the first sufficient solution:** test whether the requirement is necessary, already supported, covered by the standard library, provided by the platform, or solved by an existing dependency before adding a new system.
3. **Keep the change proportional:** prefer the smallest maintainable implementation that satisfies every acceptance criterion.
4. **Test risky logic:** add focused tests for branches, loops, parsers, money, permissions, persistence, and security-sensitive behavior.
5. **Never simplify away guardrails:** validation, error handling, security, accessibility, data integrity, and rollback remain mandatory when applicable.
6. **Show skipped work:** report what was not checked, what was deferred, and the residual risk.
7. **Review surrounding code:** inspect the touched execution flow, not just the changed lines.
8. **Measure actual gains:** record tokens, elapsed time, code churn, reuse, tests, and review findings before making performance claims.

![Minimum-sufficient implementation ladder](assets/04-minimum-sufficient-ladder.svg)

## 5.3 Decision ladder

| Step | Question | If yes |
|---:|---|---|
| 1 | Does this behavior need to exist? | If no, remove it from scope with rationale |
| 2 | Does the repository already provide it? | Reuse existing code |
| 3 | Does the language standard library provide it? | Prefer standard library |
| 4 | Does the platform/browser/runtime provide it? | Use native capability |
| 5 | Does an installed dependency already solve it? | Reuse it if compatible |
| 6 | Can a smaller design satisfy all acceptance criteria? | Choose the smaller design |
| 7 | Is custom implementation still necessary? | Implement the minimum complete solution and test risky logic |

## 5.4 What not to copy

- Do not copy Ponytail's branding, character artwork, private implementation, or command names.
- Do not reuse published benchmark figures as Intel Planning results.
- Do not assume its hooks or APIs exist in OpenCode or any other host.
- Do not interpret "less code" as permission to remove tests, validation, or operational safeguards.

## 5.5 Public benchmark context

Ponytail's public site reports a benchmark of 39 tasks with five runs each and reports reductions in lines of code, output tokens, cost, and time for its own test setup. Those numbers are project-specific and are not transferable to Intel Planning. See [Ponytail's published benchmark description](https://ponytail.dev/docs) and [repository README](https://github.com/DietrichGebert/ponytail).

Intel Planning must establish its own task set, baseline, run protocol, and independent correctness review before publishing comparative KPIs.

## 5.6 Visual references

The OpenCode mockup and KPI scorecard in this documentation are original conceptual visuals. They are not screenshots of Ponytail or screenshots of a live Intel Planning runtime. Use screenshots captured from a real, tested installation for future release evidence.
