# Intel Planning for OpenCode V2

This package provides a native OpenCode V2 server plugin and the bundled `intel-planning` skill.

## Requirements

- OpenCode 2.x with the V2 plugin API.
- Bun runtime supported by the OpenCode installation.
- No Python dependency for skill registration or slash commands. Python is required only for the optional Intel Planning CLI/package features.

## Install from a local checkout

Add the local plugin directory to your project `opencode.json` or `opencode.jsonc`:

```json
{
  "plugins": [
    { "package": "./.opencode/plugins/intel-planning" }
  ]
}
```

The repository includes a thin local entrypoint at `.opencode/plugins/intel-planning/index.ts` that re-exports this package implementation. When copying the adapter into another project, preserve both the local entrypoint directory and the `packages/opencode-plugin/` directory, or install this package from its published registry location once a release is available. Add the OpenCode plugin runtime dependency to `.opencode/package.json`:

```json
{
  "dependencies": {
    "@opencode/plugin": "2.6.3"
  }
}
```

Restart OpenCode after installing dependencies.

## Commands

| Command | Purpose |
|---|---|
| `/intel-plan` | Produce a quick, standard, or deep plan with approval gates |
| `/intel-review` | Audit requirement coverage against code and tests |
| `/intel-status` | Report progress, blockers, gates, and follow-ups |

The plugin also registers the bundled skill in OpenCode's skill registry.

## Safety boundaries

- The plugin registers skill content and prompt-forwarding commands only.
- It does not execute shell commands, edit files, install tools, create branches, open pull requests, or push commits.
- PLAN is read-only for product source code.
- Source edits remain subject to normal OpenCode permissions and explicit approval gates.
- The plugin does not collect telemetry or send project data to external services.

## Development

```bash
bun install
bun run typecheck
bun test
```

The root Python package and this OpenCode adapter are separate distribution artifacts. Publishing one does not publish the other.
