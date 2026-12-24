# Component prompt template

One file per component task at `docs/plans/specs/<slug>/prompts/PL-###.md`. Also print the compact
version for the user to paste into an agent.

Resolve everything at generation time. A pasted prompt cannot run `find`, so write the actual
`AGENTS.md` path, the actual agent ID and the actual test command into it.

Contents: 1 Compact hand-off message · 2 FOUND vs ADD · 3 Profiles · 4 Sample block · 5 Routing and verification · 6 Resolving values

## 1. Compact hand-off message

```text
[PL-###] <ComponentName>
Feature: <feature-slug>
Agent: <target-agent-id> (edit allowed)
Read: <nearest AGENTS.md path>, then <root AGENTS.md path>
Path: <path/to/ComponentName.tsx> (new)
Purpose: <one line>
Props: <prop1, prop2, onEvent>
Sample:
<ComponentName prop1={value} onEvent={handler} />
Related: <related component path>, <api path>
Constraints: <rules copied from AGENTS.md, e.g. follow existing styling; no new dependencies>
Verify: <exact test command>
Report: files changed, tests run, deviations.
```

## 2. FOUND vs ADD

- `FOUND`: the component exists. Record its path; the task adds only missing behaviour or docs. Mark `Path:` without `(new)`.
- `ADD`: it does not exist. Create the task and the prompt; mark `Path:` with `(new)`.
- Decide with evidence: `graphify def <Name>` or `rg "<Name>"` plus opening the file.

## 3. Profiles

- `quick`: minimal prompt, no `Related`.
- `standard`: the full prompt above.
- `deep`: add edge cases, accessibility (focus, roles, keyboard), performance and a test matrix per state.
- `custom`: the user's extra instructions and required sections.

## 4. Sample block

Always include one concrete sample (JSX, function call, CLI invocation or diff). Never write "similar to existing code" without showing what that means.

```diff
+ <ComponentName prop1={value} onEvent={handler} />
```

## 5. Routing and verification

Fill from `discover.py` output, not from this table. Illustrative layout for a multi-edition repo:

| Edition or package | Nearest AGENTS.md | Test command |
|---|---|---|
| `main` | `<repo>/main/AGENTS.md` | `cd <repo>/main && pnpm test -- <ComponentName>` |
| `solo` | `<repo>/solo/AGENTS.md` | `cd <repo>/solo && pnpm test -- <ComponentName>` |
| `cloud` | `<repo>/cloud-server/frontend/AGENTS.md` | `cd <repo>/cloud-server/frontend && pnpm test -- <ComponentName>` |
| `shared` | `<repo>/shared/AGENTS.md` | `cd <repo>/shared/packages/design-system && pnpm test -- <ComponentName>` |
| `rust` | `<repo>/main/AGENTS.md` | `cd <repo>/main && cargo test --manifest-path src-tauri/Cargo.toml <test>` |

If the target agent has `edit: deny`, mark the prompt **advisory** and name a build-capable agent instead.

## 6. Resolving values

| Value | How to resolve |
|---|---|
| nearest `AGENTS.md` | walk up from the component directory until one exists (`discover.py` lists them all) |
| agent ID | path under `.opencode/agents/` without `.md` (`team/reviewer.md` is `team/reviewer`) |
| test command | `discover.py` `verify_commands`, scoped to the package |
| related code | `graphify importers`/`callers` or `rg`; list only verified paths |
