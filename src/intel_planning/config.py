"""Configuration validation for .spec-plan.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config_schema import SPEC_PLAN_SCHEMA

try:
    import jsonschema

    _HAS_JSONSCHEMA = True
except ImportError:  # pragma: no cover - optional dependency
    _HAS_JSONSCHEMA = False


class ConfigValidationError(Exception):
    """Raised when .spec-plan.json fails validation."""


def load_and_validate_config(
    repo_root: Path | str = Path.cwd(),
) -> dict[str, Any]:
    """Load .spec-plan.json and validate against the JSON Schema.

    Returns the config dict if valid, or an empty dict if no config file exists.
    Raises ConfigValidationError if the config is invalid and jsonschema is available.
    """
    cfg_path = Path(repo_root).resolve() / ".spec-plan.json"
    if not cfg_path.is_file():
        return {}

    try:
        cfg = json.loads(cfg_path.read_text())
    except json.JSONDecodeError as e:
        raise ConfigValidationError(f"Invalid JSON in {cfg_path}: {e}") from e

    if not isinstance(cfg, dict):
        raise ConfigValidationError(
            f".spec-plan.json must contain a JSON object, got {type(cfg).__name__}"
        )

    if _HAS_JSONSCHEMA:
        try:
            import jsonschema

            jsonschema.validate(cfg, SPEC_PLAN_SCHEMA)
        except jsonschema.ValidationError as e:
            raise ConfigValidationError(
                f".spec-plan.json validation error: {e.message} "
                f"(path: {list(e.path)})"
            ) from e

    return cfg


__all__ = ["load_and_validate_config", "ConfigValidationError"]
