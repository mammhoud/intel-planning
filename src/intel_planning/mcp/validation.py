"""MCP stdio safety rules for intel-planning.

Shared validation for MCP server presets and manual create/update paths.
"""

from __future__ import annotations

import re
from typing import Any

from .presets import ALLOWED_STDIO_COMMANDS, UNSAFE_ARG_PATTERNS, MCP_PRESETS


def is_command_allowed(command: str) -> bool:
    """Check if a command is in the allowlist (by basename, case-insensitive)."""
    if not command or not isinstance(command, str):
        return False
    import os

    return os.path.basename(command).lower() in ALLOWED_STDIO_COMMANDS


_UNSAFE_RE = [re.compile(p) for p in UNSAFE_ARG_PATTERNS]


def are_args_safe(args: list[str]) -> bool:
    """Check that args contain no shell metacharacters or path traversal."""
    if not isinstance(args, list):
        return False
    for arg in args:
        if not isinstance(arg, str):
            return False
        for pattern in _UNSAFE_RE:
            if pattern.search(arg):
                return False
    return True


def validate_stdio_server(
    command: str | None, args: list[str] | None = None
) -> dict[str, Any]:
    """Validate a stdio MCP server definition.

    Returns {"ok": bool, "errors": list[str]}.
    """
    errors: list[str] = []

    if not command or not is_command_allowed(command):
        errors.append(
            f"Command not allowed. Allowed commands: {', '.join(ALLOWED_STDIO_COMMANDS)}"
        )
    if args and len(args) > 0 and not are_args_safe(args):
        errors.append(
            "Arguments contain disallowed characters or patterns that could lead to command injection"
        )

    return {"ok": len(errors) == 0, "errors": errors}


def find_preset(preset_id: str) -> dict[str, Any] | None:
    """Look up a preset by id."""
    for preset in MCP_PRESETS:
        if preset["id"] == preset_id:
            return preset
    return None


def prepare_preset_install(
    preset: dict[str, Any],
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Turn a preset into a server row, validating with shared rules.

    Returns {"ok": True, "data": {...}} or {"ok": False, "errors": [...]}.
    """
    overrides = overrides or {}
    errors: list[str] = []

    if preset["type"] == "stdio":
        validation = validate_stdio_server(preset.get("command"), preset.get("args"))
        errors.extend(validation["errors"])
    elif not preset.get("url"):
        errors.append(f"{preset['type']} transport requires a URL")

    # Check required env vars
    for env_var in preset.get("env_required", []):
        import os

        if not os.environ.get(env_var):
            errors.append(f"Required environment variable not set: {env_var}")

    if errors:
        return {"ok": False, "errors": errors}

    return {
        "ok": True,
        "data": {
            "name": preset["name"],
            "description": preset["description"],
            "type": preset["type"],
            "command": preset.get("command"),
            "args": preset.get("args"),
            "url": preset.get("url"),
            "env": overrides.get("env"),
            "headers": overrides.get("headers"),
            "isEnabled": True,
        },
    }


__all__ = [
    "is_command_allowed",
    "are_args_safe",
    "validate_stdio_server",
    "find_preset",
    "prepare_preset_install",
]
