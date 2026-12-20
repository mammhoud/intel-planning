"""Tests for config validation."""

import json
import pytest
from intel_planning.config import load_and_validate_config, ConfigValidationError


def test_load_config_no_file(tmp_path):
    """No .spec-plan.json returns empty dict."""
    assert load_and_validate_config(str(tmp_path)) == {}


def test_load_config_valid(tmp_path):
    """Valid config loads successfully."""
    cfg = {"docs_root": "docs/plans", "progress_tracking": True}
    (tmp_path / ".spec-plan.json").write_text(json.dumps(cfg))
    result = load_and_validate_config(str(tmp_path))
    assert result["docs_root"] == "docs/plans"
    assert result["progress_tracking"] is True


def test_load_config_invalid_json(tmp_path):
    """Invalid JSON raises ConfigValidationError."""
    (tmp_path / ".spec-plan.json").write_text("{invalid json")
    with pytest.raises(ConfigValidationError):
        load_and_validate_config(str(tmp_path))


def test_load_config_not_object(tmp_path):
    """Non-object JSON raises ConfigValidationError."""
    (tmp_path / ".spec-plan.json").write_text("[1, 2, 3]")
    with pytest.raises(ConfigValidationError):
        load_and_validate_config(str(tmp_path))
