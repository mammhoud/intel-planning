# MCP Integration

Register MCP tool presets and validate stdio commands for spec-plan-docs workflows.

## MCP Tool Presets (from notes project)

These presets are available for use with spec-plan-docs tasks:

| Preset | Type | Command | Purpose |
|--------|------|---------|---------|
| filesystem | stdio | npx -y @modelcontextprotocol/server-filesystem . | Read/search files |
| git | stdio | npx -y @modelcontextprotocol/server-git --repository . | Inspect commits/diffs |
| fetch | stdio | npx -y @modelcontextprotocol/server-fetch | Fetch URLs to markdown |
| memory | stdio | npx -y @modelcontextprotocol/server-memory | Persistent knowledge graph |
| sequential-thinking | stdio | npx -y @modelcontextprotocol/server-sequential-thinking | Step-by-step reasoning |
| time | stdio | npx -y @modelcontextprotocol/server-time | Current time/timezone |

## Validation

All stdio presets pass `validateStdioServer()` (command allowlist + arg safety).
See `mcpValidation.ts` in the notes project for the shared validation rules.

## Usage

MCP tools can be installed via the notes project's `installPreset` TRPC procedure
or manually added to the project's MCP server config.