# Project Environment Lens and Role Matrix

## Objective

Before proposing architecture or delegating implementation, establish what project actually exists. Infer only from inspected repository evidence; never treat a conventional stack as a fact.

## Environment lens

Inspect in this order, using targeted reads rather than dumping the repository:

1. **Repository state:** root, branch, commit, dirty state, monorepo/workspace boundaries, submodules, generated directories.
2. **Instructions:** root and scoped `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, editor/agent rules and contribution guidance.
3. **Manifests and lockfiles:** `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle*`, `composer.json`, `Gemfile`, `*.sln`, `Dockerfile`, compose files, workspace manifests and lockfiles.
4. **Runtime and toolchain:** version files, CI matrices, container images, task runners, compiler/interpreter versions, package managers.
5. **Application structure:** entry points, apps/packages, API boundaries, domain modules, data access, UI routes/components, infra and deployment.
6. **Quality system:** tests, fixtures, lint/type-check/format/build commands, coverage policy, migrations, security scans.
7. **Operational context:** environment templates (never values/secrets), deployment manifests, observability, feature flags, release workflows.
8. **Documentation and recent history:** architecture decisions, changelog, release notes, recent commits and active plans.

### Evidence confidence

| Level | Meaning | Allowed wording |
|---|---|---|
| Confirmed | Directly read manifest/config/source or ran a command | "The project uses..." |
| Corroborated | Two independent repository signals agree | "Evidence indicates..." |
| Inferred | One indirect signal or naming convention | "Likely..." / "Needs verification" |
| Unknown | Not inspected or contradictory | "Unknown"; create a discovery task if material |

Record each finding with `path`, `symbol/section`, `observed_value`, `confidence`, `checked_at`, and `impact_on_plan`. Record tool versions and command output only when actually observed. Exclude secret values and redact credentials.

### Environment snapshot

Produce a compact `environment.md` or an Environment section in `analysis.md`:

- Repository/workspace layout and relevant package boundaries
- Languages, frameworks, runtimes and versions (with evidence paths)
- Package managers and lockfile state
- Build, test, lint, type-check and migration commands
- Runtime/deployment assumptions
- Agent instructions and permission boundaries
- Existing patterns to reuse
- Unknowns, conflicts and stale evidence
- Base commit and snapshot timestamp

Do not create a permanent inventory for a one-file micro task. For micro/quick work, include only relevant environment facts inline.

## Role catalogue

Roles are responsibility profiles, not claims about available agents or people. Assign an actual agent/person only after confirming its identity, tools, permissions, context window and skills. One agent may hold multiple roles for a small change; high-risk work requires independent review.

| Role | Responsibility | Typical artifacts |
|---|---|---|
| Product/Requirements Analyst | Scope, user outcomes, acceptance criteria, prioritization | brief, usecase, REQ matrix |
| Repository/Environment Analyst | Project lens, dependency and instruction discovery | environment snapshot, analysis |
| Architect/Tech Lead | Boundaries, design, trade-offs, migration strategy | ADR, design, dependency map |
| Backend Engineer | Domain logic, APIs, persistence, jobs | handlers, services, models, migrations |
| Frontend Engineer | UI, state, accessibility, client integration | pages, components, styles |
| Data Engineer | Pipelines, schemas, quality, lineage | ETL, SQL, data contracts |
| DevOps/Platform Engineer | CI/CD, containers, deployment, observability | workflows, Docker, IaC |
| QA/Test Engineer | Test strategy, regression, fixtures, acceptance evidence | tests, test reports |
| Security/Privacy Reviewer | Threats, authorization, secrets, data handling | threat model, security findings |
| Documentation Engineer | User/developer docs, examples, release notes | README, guides, API docs |
| Integrator/Release Engineer | Merge, compatibility, release and rollback | integration report, changelog |
| Independent Reviewer | Challenge assumptions and verify evidence | review report, residual risks |

## Competency levels

Use levels to size work and review, not to label a person permanently:

- **L1 — Guided:** bounded changes, exact paths and examples supplied; pair with a reviewer.
- **L2 — Independent:** owns a small feature, tests and documentation within established patterns.
- **L3 — Senior:** handles cross-module design, migration, performance and integration trade-offs.
- **L4 — Lead/Principal:** sets architecture, risk policy, sequencing, technical standards and release decisions.

Every assignment records `role`, `level`, `owner/agent`, `permissions`, `scope`, `deliverables`, `reviewer`, and `verification`. Do not infer competence from model/provider names.

## File-type responsibility matrix

| File family | Primary role | Review role | Typical verification |
|---|---|---|---|
| `*.py`, `*.rs`, `*.go`, `*.java`, `*.ts`, `*.tsx`, `*.js` | Relevant language engineer | Senior engineer + QA | focused tests, lint, type/build |
| `*.sql`, migrations, schemas | Backend/Data engineer | Architect + QA | migration/rollback, constraints, data tests |
| `*.html`, `*.css`, `*.scss`, UI assets | Frontend engineer | Accessibility/UX reviewer | visual, responsive, a11y checks |
| `*.json`, `*.yaml`, `*.toml`, `*.ini`, `*.env.example` | Owning engineer/Platform | Security + reviewer | schema/config validation; never expose secrets |
| `Dockerfile`, compose, Terraform, workflows | Platform engineer | Security + release | build, policy, deployment validation |
| tests, fixtures, snapshots | QA + feature engineer | Independent reviewer | deterministic focused and regression tests |
| `*.md`, docs, ADRs, changelogs | Documentation engineer + domain owner | Tech lead | links, examples, consistency, docs build |
| lockfiles and dependency manifests | Package owner | Platform/security | reproducible install, audit, version consistency |
| generated files/binaries | Build/release owner | Integrator | reproducible generation; avoid hand edits |

Treat this as a starting matrix. Confirm repository conventions and ownership files (CODEOWNERS, package ownership, scoped instructions) before assignment.

## Delegation and file ownership

- Delegate by bounded deliverable and file ownership, not vague job titles.
- Parallelize only independent file sets or tasks with explicit interface contracts.
- Never let two agents write the same file concurrently.
- Give each delegate only relevant instructions, environment facts, excerpts, acceptance criteria and verification commands.
- Keep architecture decisions, cross-cutting migrations and final integration under a named lead.
- Require the delegate to return changed paths, decisions, commands/results, unresolved issues and evidence.
- If role/permission/tool availability is unknown, assign `unassigned` and keep the task in planning; do not pretend delegation occurred.
