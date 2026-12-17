"""Regression tests for the required-middleware guard.

``configs/base/middlewares.py`` filters MIDDLEWARE down to what the active
environment can import, which used to drop the language middleware whenever its
module raised ``AppRegistryNotReady`` (it imports Django models, so it always
does while settings are being built). These tests load that settings fragment
in isolation and simulate both import outcomes.
"""

import importlib
import importlib.util
from pathlib import Path

import pytest
from django.core.exceptions import AppRegistryNotReady, ImproperlyConfigured

SOURCE = Path(__file__).resolve().parent.parent / "base" / "middlewares.py"
LANGUAGE = "django_fusion.core.middlewares.language.DefaultLanguageMiddleware"
ACCESS = "django_fusion.core.middlewares.access.RoleBasedAccessMiddleware"


def load_middlewares(monkeypatch, import_module):
    """Execute the settings fragment with ``importlib.import_module`` patched."""
    monkeypatch.setattr(importlib, "import_module", import_module)
    spec = importlib.util.spec_from_file_location("middlewares_under_test", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_missing_required_module_fails_loudly(monkeypatch):
    real_import_module = importlib.import_module

    def import_module(name, *args, **kwargs):
        if name == "django_fusion.core.middlewares.language":
            raise ModuleNotFoundError("No module named 'django_fusion'")
        return real_import_module(name, *args, **kwargs)

    with pytest.raises(ImproperlyConfigured) as excinfo:
        load_middlewares(monkeypatch, import_module)

    message = str(excinfo.value)
    assert LANGUAGE in message, "the failing entry must be named"
    assert "No module named 'django_fusion'" in message, "the cause must be shown"


def test_app_registry_not_ready_keeps_the_entry(monkeypatch):
    real_import_module = importlib.import_module

    def import_module(name, *args, **kwargs):
        if name.startswith("django_fusion.core.middlewares"):
            raise AppRegistryNotReady("Apps aren't loaded yet.")
        return real_import_module(name, *args, **kwargs)

    module = load_middlewares(monkeypatch, import_module)

    assert LANGUAGE in module.MIDDLEWARE
    assert ACCESS in module.MIDDLEWARE
