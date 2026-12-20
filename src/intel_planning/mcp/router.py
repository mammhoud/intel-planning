"""MCP server router for intel-planning."""

from __future__ import annotations

from typing import Any

from .validation import find_preset, prepare_preset_install, MCP_PRESETS


def list_presets() -> list[dict[str, Any]]:
    """List all available MCP presets (safe public fields only)."""
    return [
        {
            "id": p["id"],
            "name": p["name"],
            "description": p["description"],
            "type": p["type"],
            "command": p.get("command"),
            "args": p.get("args"),
            "url": p.get("url"),
            "docs": p.get("docs"),
            "env_required": p.get("env_required", []),
        }
        for p in MCP_PRESETS
    ]


def install_preset(
    preset_id: str,
    env: dict[str, Any] | None = None,
    headers: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Install an MCP preset with validation.

    Returns the prepared server data or raises ValueError on failure.
    """
    preset = find_preset(preset_id)
    if not preset:
        raise ValueError(f"MCP preset not found: {preset_id}")

    result = prepare_preset_install(preset, {"env": env, "headers": headers})
    if not result["ok"]:
        raise ValueError("; ".join(result["errors"]))

    return result["data"]


__all__ = ["list_presets", "install_preset", "MCP_PRESETS"]
