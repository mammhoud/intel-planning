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