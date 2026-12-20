# Simulation Guide

Guide to project design simulation (project-design.md + simulation.md).

## What to Simulate

For each spec, simulate:

1. **Planned vs Implemented matrix** — per area (Routes, Models, Frontend, Tests, Docs, Config)
2. **Code simulation** — simulated code blocks for unimplemented components
3. **Architecture simulation** — request/response flows, data paths
4. **Best practices** — which practices applied, where, and status
5. **Runtime simulation** — step-by-step execution trace

## simulation.md Format

Each flow gets a ` ```text ` block:

```
[START] PL-001
  ↳ Trigger: <change>
  ↳ Status: IMPLEMENTED | NOT IMPLEMENTED
  ↳ Steps:
      1. Receive request / event
      2. Validate input against AGENTS.md rules
      3. Execute service-layer operation
      4. Persist to database
      5. Return response / emit event
  ↳ Verify: <verify>
[END] PL-001
```

## Rules

- Read-only: never modify source code during simulation.
- Mark simulated code with `// Simulated - not yet implemented`.
- "Implemented" must be provable via `rg` / `git`.
- Reflect the real stack (Django + Astro + Tauri + Postgres/SurrealdB).