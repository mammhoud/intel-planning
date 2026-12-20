# Component Prompt Template

Use this for `prompts/PL-###.md` (component requests).

```markdown
# Component Prompt — PL-###: <ComponentName>

## Trigger

COMPONENT feature=<slug> add=<ComponentName> path=<path>

## Search Result

- FOUND at: `<real-path>`  OR  ADD (new component at `<path>`)

## Task Reference

- PL-###: `<task one-line summary>`
- Paths: `<real file paths>`
- AGENTS.md scope: `<real AGENTS.md path>`
- Agent ID: `<real agent ID>`
- Test command: `<real test command>`

## Component Specification

- **Purpose:** <one sentence>
- **Props / API:** <props or parameters>
- **Sample:** `<ComponentName prop={value} />`
- **Conventions:** BEM classes, `cn()` for class merging, shadcn/ui primitives
- **Tests:** <test file path and what it verifies>

## Short Message (paste into agent)

"Add <ComponentName> at <path>. Purpose: <purpose>. Props: <props>. Sample: <sample>. Follow AGENTS.md at <path>. Verify with <test command>."
```

## Rules

- Every value resolved: real AGENTS.md path, real agent ID, real test command.
- Never claim a component exists without opening it.
- If the target agent has `edit: deny`, mark the prompt advisory and name a build-capable agent.

## Bounded role-aware prompt

For non-trivial hand-offs, use `references/prompt-ponytail.md`. Include the verified role and level, exact owned files, only the environment facts needed for the task, relevant source excerpts, constraints, REQ/PL acceptance criteria, dependencies, exact verification commands and a structured return report. Do not send full repository dumps or full skill documents.

If a task touches a deprecated feature, include its lifecycle dates, source, replacement task and migration boundary. Do not ask an agent to extend a deprecated contract unless the plan explicitly authorizes a temporary compatibility bridge.
