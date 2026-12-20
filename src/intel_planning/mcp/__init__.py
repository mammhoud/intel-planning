"""MCP (Model Context Protocol) integration for intel-planning.

Provides bundled MCP server presets, stdio safety validation, and a router
for installing presets into agent projects.
"""

from .presets import (
    MCP_PRESETS,
    INTEL_PLANNING_PRESETS,
    ALLOWED_STDIO_COMMANDS,
    UNSAFE_ARG_PATTERNS,
)
from .validation import (
    is_command_allowed,
    are_args_safe,
    validate_stdio_server,
    find_preset,
    prepare_preset_install,
)
from .router import list_presets, install_preset

__all__ = [
    "MCP_PRESETS",
    "INTEL_PLANNING_PRESETS",
    "ALLOWED_STDIO_COMMANDS",
    "UNSAFE_ARG_PATTERNS",
    "is_command_allowed",
    "are_args_safe",
    "validate_stdio_server",
    "find_preset",
    "prepare_preset_install",
    "list_presets",
    "install_preset",
]
