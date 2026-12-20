# MCP Integration for intel-planning

## MCP Tool Presets

These presets are available for use with intel-planning tasks (MCP-INTEGRATE mode):

| Preset | Type | Command | Purpose | Env Required |
|--------|------|---------|---------|--------------|
| filesystem | stdio | `npx -y @modelcontextprotocol/server-filesystem .` | Read/search spec files | — |
| git | stdio | `npx -y @modelcontextprotocol/server-git --repository .` | Inspect commits/diffs/branches | — |
| fetch | stdio | `npx -y @modelcontextprotocol/server-fetch` | Fetch URLs for research | — |
| memory | stdio | `npx -y @modelcontextprotocol/server-memory` | Persistent knowledge graph | — |
| sequential-thinking | stdio | `npx -y @modelcontextprotocol/server-sequential-thinking` | Step-by-step planning reasoning | — |
| time | stdio | `npx -y @modelcontextprotocol/server-time` | Timestamps for timeline records | — |
| github | stdio | `npx -y mcp-remote https://api.githubcopilot.com/mcp/` | GitHub repos, issues, PRs | `GITHUB_TOKEN` |
| notion | stdio | `npx -y mcp-remote https://mcp.notion.com/mcp` | Notion pages and databases | `NOTION_TOKEN` |
| todoist | stdio | `npx -y todoist-mcp` | Todoist tasks and projects | `TODOIST_API_TOKEN` |

## Skill-Discovery-Relevant Presets

For intel-planning workflows, these presets are most relevant:

- **filesystem** — read/write spec files (`usecase.md`, `plan.md`, `progress.md`)
- **git** — inspect commits, diffs, branches for spec history
- **fetch** — fetch URLs for external research during ANALYZE
- **sequential-thinking** — step-by-step reasoning for complex planning decisions
- **time** — timestamps for hash-chained timeline records

## Validation

All stdio presets pass `validate_stdio_server()` (command allowlist + arg safety).
See `mcp/validation.py` for the shared validation rules.

## Installation

Presets can be installed via the `install_preset()` function in `mcp/router.py`:

```python
from intel_planning.mcp.router import install_preset

server = install_preset("filesystem")
# or with env overrides
server = install_preset("github", env={"GITHUB_TOKEN": "..."})
```

## Security Rules

- **Command allowlist**: `npx`, `node`, `python`, `python3`, `bun`, `deno` only
- **Arg safety**: No shell metacharacters (`; & | \` $`), no path traversal (`..`), no redirects (`>`, `<`)
- **Required env**: Presets with `env_required` fail if the env var is not set
