"""pytest configuration for operit-custom-platform.

Uses the real project settings (inherited via tests.test_settings) with
SQLite override so domain models and Wagtail-dependent apps work in tests.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# ── Path setup ──────────────────────────────────────────────────────────────
_SITE_DIR = Path(__file__).resolve().parent.parent  # Clients/operit-custom-platform/backend

for _path in (
    str(_SITE_DIR),          # backend/
    str(_SITE_DIR / "www"),  # backend/www/
    str(_SITE_DIR.parent),   # operit-custom-platform/
):
    if _path in sys.path:
        sys.path.remove(_path)
    sys.path.insert(0, _path)

# ── Use test settings (real INSTALLED_APPS + SQLite) ────────────────────────
os.environ["DJANGO_SETTINGS_MODULE"] = "tests.test_settings"

# ── Bootstrap Django ────────────────────────────────────────────────────────
import django

# Apply workarounds before Django setup
sys.modules.setdefault('unfold', type(django)('unfold'))
sys.modules['unfold'].__version__ = '1.0.0'
sys.modules.setdefault('unfold.admin', type(django)('unfold.admin'))

from django.contrib import admin as _admin
class ModelAdmin(_admin.ModelAdmin):
    compressed_fields = ()
    warn_unsaved_changes = False
    list_filter_submit = False
class StackedInline(_admin.StackedInline): pass
class TabularInline(_admin.TabularInline): pass
sys.modules['unfold.admin'].ModelAdmin = ModelAdmin
sys.modules['unfold.admin'].StackedInline = StackedInline
sys.modules['unfold.admin'].TabularInline = TabularInline

from django.conf import settings
settings.INSTALLED_APPS = tuple(app for app in settings.INSTALLED_APPS if app not in ('unfold',))
django.setup()

# Patch wagtail API to avoid pages Union issue
try:
    import wagtail.api.v3.routers.pages as wp
    wp.page_models = list(wp.page_models) + [type(sys)('FakePage')]
except Exception:
    pass

django.setup()
