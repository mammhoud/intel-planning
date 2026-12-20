"""JSON Schema for .spec-plan.json configuration."""

SPEC_PLAN_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "spec-plan-docs config",
    "description": "Optional configuration for spec-plan-docs skill behavior.",
    "type": "object",
    "properties": {
        "docs_root": {
            "type": "string",
            "description": "Override docs root directory (relative to repo root)",
            "default": "docs/plans",
        },
        "specs_dir": {
            "type": "string",
            "description": "Override specs directory (relative to docs root)",
            "default": "specs",
        },
        "reserved_tags": {
            "type": "array",
            "items": {"type": "string", "pattern": "^PL-\\d{3}$"},
            "description": "Canonical tags that must not be redefined",
            "default": ["PL-000"],
        },
        "plan_exclude_dirs": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Directories excluded from plan placement",
            "default": ["node_modules", ".git", "build", "dist"],
        },
        "analysis_engine": {
            "type": "string",
            "enum": ["skill-discovery", "graphify", "grep"],
            "description": "Analysis engine to use",
            "default": "skill-discovery",
        },
        "skill_engine": {
            "type": "string",
            "enum": ["skill-discovery"],
            "description": "Skill discovery engine",
            "default": "skill-discovery",
        },
        "progress_tracking": {
            "type": "boolean",
            "description": "Require progress.md per spec",
            "default": True,
        },
        "project_design": {
            "type": "boolean",
            "description": "Require project-design.md + simulation.md in DESIGN mode",
            "default": True,
        },
    },
    "additionalProperties": False,
}

# Example config for documentation
EXAMPLE_CONFIG = {
    "docs_root": "docs/plans",
    "specs_dir": "specs",
    "reserved_tags": ["PL-000"],
    "plan_exclude_dirs": ["node_modules", ".git", "build", "dist"],
    "analysis_engine": "skill-discovery",
    "skill_engine": "skill-discovery",
    "progress_tracking": True,
    "project_design": True,
}

__all__ = ["SPEC_PLAN_SCHEMA", "EXAMPLE_CONFIG"]
