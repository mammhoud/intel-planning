# Intel Planning for OpenCode V2

This package provides the OpenCode V2 plugin implementation and the bundled Intel Planning skill.

## Requirements

- OpenCode with the V2 plugin API.
- Bun runtime supported by the OpenCode installation.
- Python is not required for plugin/skill registration. It is required only for the optional Python CLI and repository scripts.

## Install from this repository

The repository already contains the local plugin entrypoint at .opencode/plugins/intel-planning/index.ts. OpenCode automatically discovers local plugins placed in .opencode/plugins, so do not add this same local plugin path to opencode.json as well.

When copying this adapter into another project, preserve both:
- .opencode/plugins/intel-planning/index.ts
- packages/opencode-plugin/src and its package metadata

Add the runtime dependency to the target project's .opencode/package.json:

```json
{
  "private": true,
  "dependencies": {
    "@opencode/plugin": "2.6.3"
  }
}
```

Run bun install from the target project root and restart OpenCode. Confirm the plugin is loaded using the OpenCode logs and debug configuration. The version is intentionally pinned to the tested V2 SDK line; update it only with a corresponding typecheck and host-runtime test.

## Install as a published package

The package can be installed through the OpenCode plugin registry after a maintainer publishes a release. No registry publication is implied by the source checkout or GitHub release-artifact workflow.

## Commands

| Command | Purpose |
|---|---|
| /intel-plan | Produce a quick, standard, or deep plan with approval gates |
| /intel-review | Audit requirement coverage against code and tests |
| /intel-status | Report progress, blockers, gates, and follow-ups |\n| /intel-followup | Create evidence-linked follow-up tasks and reconcile blockers |\n| /intel-deprecations | Audit lifecycle dates, replacements, and dependent tasks |\n| /intel-adaptive | Verify the learning ledger and review labeled adaptive metrics |

The plugin also registers the bundled skill in OpenCode's skill registry. Commands forward bounded instructions to the host agent; they do not grant permissions or execute privileged actions.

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
