# Project Design Reference

Writing `project-design.md` and `simulation.md` (DESIGN mode / Step 7).

## project-design.md Structure

```
# Project Design: <feature-slug>

## 1. Planned vs Implemented Matrix

| Area | Planned | Implemented | Gap | Owner | Priority |
|------|---------|-------------|-----|-------|----------|

## 2. Code Simulation

For each planned component not yet implemented, show simulated code with a
`// Simulated - not yet implemented` header.

## 3. Architecture Simulation

Text or mermaid diagram of request/response flows, data paths, component interactions.

## 4. Best Practices Applied

| Practice | Source | Applied To | Status |

## 5. What Actually Happens (Runtime Simulation)

Step-by-step trace of code execution for each major flow.
```

## simulation.md Structure

```
# Simulation: <feature-slug>

## Execution Traces

### Flow: PL-001 — <scope>

```text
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
```

## Rules

- Read-only: never modify source code.
- Simulated code blocks must be clearly marked `// Simulated - not yet implemented`.
- "Implemented" status must be provable via `rg` / `git` in the working tree.
- Architecture simulation should reflect the real stack (Django + Astro + Tauri + Postgres/SurrealdB as applicable).