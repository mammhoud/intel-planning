# Cost-Efficient Coding Prompts and Ponytail-Inspired Workflow

## Scope

Use the public, minimum-sufficient engineering principles documented in `docs/05-ponytail-principles.md`. This is framework-neutral guidance. Do not assume a Ponytail runtime, API, hook, package or agent exists in the target project without inspecting its manifest and documentation.

## Prompt construction

Build prompts from verified, task-local facts. A coding hand-off should contain:

1. **Outcome:** one observable result, not a broad aspiration.
2. **Context:** only the relevant architecture and environment facts, each with source path.
3. **Ownership:** role, competency level, exact files owned, and prohibited files.
4. **Constraints:** compatibility, security, style, existing patterns, no-go changes.
5. **Change contract:** expected behavior, input/output examples, edge cases.
6. **Acceptance:** observable criteria mapped to REQ/PL identifiers.
7. **Verification:** exact commands and expected signals, clearly marked unverified if not run.
8. **Return format:** changed paths, summary, tests, evidence, risks, follow-ups.

## Prompt budget ladder

- **Micro:** one sentence outcome + path + acceptance check.
- **Quick:** compact task brief + exact paths + pattern to reuse + focused test.
- **Standard:** include relevant environment snapshot, dependencies, requirement traceability, risks and hand-off contract.
- **Deep/Critical:** include alternatives, threat/failure analysis, migration/rollback, staged checks and independent review.

Never send full repository files, entire skills, or broad directory dumps when a targeted excerpt or evidence index is sufficient. Do not omit safety-critical context to save tokens.

## Ponytail-inspired implementation loop

1. Read the existing path and trace the actual call chain.
2. Search for existing helpers, platform capabilities and dependencies before adding abstractions.
3. Choose the smallest design that satisfies all acceptance criteria.
4. Change one coherent slice and preserve existing contracts.
5. Test risky branches and integration boundaries.
6. Review surrounding code and report skipped checks.
7. Measure actual cost and quality; do not claim savings from prompt length alone.

## Reusable hand-off prompt

```text
Role: <verified role> | Level: <L1-L4> | Owner: <confirmed agent/person>
Outcome: <one observable result>
Environment: <only verified stack/runtime facts with evidence paths>
Owned files: <exact paths>
Do not edit: <protected/shared paths>
Existing pattern to reuse: <symbol/path and why>
Requirements: <REQ IDs and concise acceptance criteria>
Dependencies: <PL IDs and interface contracts>
Constraints: <compatibility/security/performance/style>
Implementation: <smallest complete change; no speculative refactor>
Verification: <exact commands; state whether each was run>
Return: changed paths, summary, evidence, test output, risks, follow-ups
```

## Cost and quality accounting

Track prompt bytes/tokens when the host exposes reliable counts; otherwise record proxies: files/bytes inspected, excerpts sent, skills read, context reused, changed files, review cycles and verification commands. Compare equivalent tasks and include correctness/rework. Smaller prompts are not a win if they cause missed requirements or extra iterations.

## Anti-patterns

- "Fix everything" without a boundary or acceptance criteria.
- Asking a junior/guided role to make unreviewed architecture or security decisions.
- Parallel agents editing the same file.
- Copying large source files into every prompt.
- Inventing commands, paths, package versions or runtime behavior.
- Claiming tests passed because a prompt requested them.
- Treating generated plans or forecasts as implementation evidence.
