"""Regression tests for the safe LMS fixture loader."""

from __future__ import annotations

import io
import sys
import os
from unittest.mock import patch

import django
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.conf import settings

# ── Bootstrap Django (with workarounds) ──────────────────────────────────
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

os.environ['DJANGO_SETTINGS_MODULE']='tests.test_settings'
settings.INSTALLED_APPS = tuple(app for app in settings.INSTALLED_APPS if app not in ('unfold',))
django.setup()

User = get_user_model()


@override_settings(ROOT_URLCONF="tests.urls")
class LoadDataCommandTests(TestCase):
    """Ensure loader preview mode and user handling are safe."""

    def test_dry_run_preserves_existing_content_by_default(self):
        output = io.StringIO()

        # --dry-run is the CLI form accepted by the command
        call_command("load_data", "--dry-run", stdout=output)

        rendered = output.getvalue()
        assert "Dry-run: ✅" in rendered
        assert "Replace existing content: ❌" in rendered
        assert "✅ (preserved)" in rendered or "DRY RUN — no data was loaded" in rendered

    @patch.dict("os.environ", {}, clear=True)
    @patch("apps.core.management.commands.load_data.call_command")
    def test_existing_user_is_preserved_without_superuser_password(
        self, mocked_call_command
    ):
        existing = User.objects.create_user(
            username="admin",
            email="existing@example.com",
            password="existing-password",
        )

        call_command("load_data", stdout=io.StringIO())

        existing.refresh_from_db()
        assert User.objects.filter(username="admin").count() == 1
        assert existing.email == "existing@example.com"
        assert mocked_call_command.call_args_list
        fixture_call = mocked_call_command.call_args_list[0]
        assert fixture_call.args[0] == "loaddata"
        assert fixture_call.kwargs == {"verbosity": 0}
        assert fixture_call.args[1].endswith("assets/fixtures/dump-data.json")
