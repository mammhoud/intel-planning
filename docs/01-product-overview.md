# 01. Product overview

## 1.1 Purpose

Intel Planning helps coding agents and engineering teams turn a feature request into a traceable, verifiable delivery plan. It combines requirement analysis, repository evidence, skill selection, task planning, implementation tracking, documentation, and follow-up review.

The design goal is not to produce more planning text. It is to reduce unnecessary context and implementation while preserving correctness, security, and test coverage.

## 1.2 Main capabilities

| Capability | Output | Verification |
|---|---|---|
| Intake and analysis | Feature brief, footprint, constraints | Evidence paths and assumptions |
| Option comparison | Weighted option table | Explicit criteria and trade-offs |
| Requirement traceability | REQ-to-PL-to-code/test matrix | Every in-scope requirement mapped |
| Skill discovery | Active/disabled capability report | Installed path + relevance evidence |
| Predictive impact | Candidate paths, risks, tests | Confidence and evidence stated |
| Execution tracking | Progress and hash-chained timeline | Integrity verification |
| Documentation | Numbered docs, diagrams, hand-offs | Links and lint checks |
| Closeout | Residual risks and follow-ups | No hidden release blockers |

## 1.3 Operating profiles

| Profile | Choose when | Minimum output |
|---|---|---|
| Quick | Bounded, low-risk change | Scope, tasks, acceptance checks, gaps |
| Standard | Multi-file feature or moderate uncertainty | Requirement matrix, impact, plan, focused diagrams |
| Deep | Security, migrations, architecture, broad integration | Standard artifacts plus alternatives, risk analysis, staged verification |

Choose the lowest profile that safely covers the work. Escalate when repository evidence or risk requires it, not because the prompt is long.

## 1.4 Architecture

![Delivery lifecycle diagram](assets/03-delivery-lifecycle.svg)

| Layer | Responsibility | Boundary |
|---|---|---|
| Skill | Agent workflow and policy | Instructions only; no hidden execution |
| OpenCode plugin | Skill registration and slash commands | No shell execution or automatic source edits |
| Python package | Deterministic planning utilities and CLI | Local execution, standard-library runtime |
| Scripts/templates | Discovery, tags, linting, spec artifacts | Explicit paths and bounded scans |
| Project repository | Actual product code and tests | Changed only after plan approval |

## 1.5 Non-goals

- Replacing the agent's reasoning or the project's test suite.
- Guaranteeing that heuristic forecasts are correct.
- Claiming measured token, time, or cost savings without a baseline.
- Automatically installing third-party skills or MCP servers.
- Automatically merging pull requests or pushing changes.
- Treating a generated plan as proof that a feature works.

## 1.6 Completion definition

A requirement is **verified** only when its acceptance criteria are satisfied by implementation evidence and test evidence. A feature cannot be called complete while a release-blocking requirement remains open, blocked, or unverified.
