# MCP Server Presets (stdio and remote transports)

# Bundled MCP preset catalog for intel-planning integration.
# Every stdio preset passes validateStdioServer() on install.
# Remote (SSE/streamable-http) presets require a URL and API key env var.

MCP_PRESETS = [
    {
        "id": "filesystem",
        "name": "Filesystem",
        "description": "Read and search files under a directory you choose.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "."],
    },
    {
        "id": "git",
        "name": "Git",
        "description": "Inspect commits, diffs and branches of the current repository.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-git", "--repository", "."],
    },
    {
        "id": "fetch",
        "name": "Fetch",
        "description": "Fetch a URL and convert it to markdown for the model.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-fetch"],
    },
    {
        "id": "memory",
        "name": "Memory",
        "description": "A persistent knowledge-graph memory for the assistant.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-memory"],
    },
    {
        "id": "sequential-thinking",
        "name": "Sequential thinking",
        "description": "Structured, step-by-step reasoning helper.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"],
    },
    {
        "id": "time",
        "name": "Time",
        "description": "Current time and timezone conversion.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-time"],
    },
    {
        "id": "github",
        "name": "GitHub",
        "description": "Read and act on GitHub repositories, issues and pull requests.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "mcp-remote", "https://api.githubcopilot.com/mcp/"],
        "env_required": ["GITHUB_TOKEN"],
        "docs": "https://docs.github.com/en/copilot/concepts/mcp",
    },
    {
        "id": "notion",
        "name": "Notion",
        "description": "Read and write Notion pages and databases.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "mcp-remote", "https://mcp.notion.com/mcp"],
        "env_required": ["NOTION_TOKEN"],
        "docs": "https://developers.notion.com/guides/mcp/",
    },
    {
        "id": "todoist",
        "name": "Todoist",
        "description": "Read and update Todoist tasks and projects.",
        "type": "stdio",
        "command": "npx",
        "args": ["-y", "todoist-mcp"],
        "env_required": ["TODOIST_API_TOKEN"],
    },
]

ALLOWED_STDIO_COMMANDS = ["npx", "node", "python", "python3", "bun", "deno"]

UNSAFE_ARG_PATTERNS = [
    r"[;&|`$]",
    r"\$\(\)",
    r"`",
    r">\s*/",
    r"/etc/",
    r"/proc/",
    r"/sys/",
    r"\.\.",
    r"&&",
    r"\|\|",
    r"<|>",
]

# Skill-discovery-relevant presets for intel-planning workflows
INTEL_PLANNING_PRESETS = [
    "filesystem",   # read/write spec files
    "git",          # inspect commits, diffs, branches
    "fetch",        # fetch URLs for research
    "sequential-thinking",  # step-by-step planning reasoning
    "time",         # timestamps for timeline records
]

__all__ = ["MCP_PRESETS", "INTEL_PLANNING_PRESETS", "ALLOWED_STDIO_COMMANDS", "UNSAFE_ARG_PATTERNS"]
