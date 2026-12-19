"""Tests for plugin toggle persistence, admin and CLI controls."""

from __future__ import annotations

from io import StringIO
from unittest import mock

from django.contrib import admin
from django.core.management import call_command
from django.db import DatabaseError
from django.test import TestCase

from .catalogue import PLUGINS, disabled_plugin_names, enabled_plugins
from .models import PluginState


class PluginToggleTests(TestCase):
    def test_missing_row_means_plugin_enabled(self):
        self.assertNotIn("blog", disabled_plugin_names())
        self.assertIn("blog", {entry.name for entry in enabled_plugins()})

    def test_disabled_plugin_is_excluded_from_enabled_plugins(self):
        PluginState.objects.create(plugin_name="blog", enabled=False)
        self.assertEqual(disabled_plugin_names(), {"blog"})
        self.assertNotIn("blog", {entry.name for entry in enabled_plugins()})
        # Other plugins keep loading.
        self.assertIn("learning", {entry.name for entry in enabled_plugins()})

    def test_reenabling_restores_plugin(self):
        state = PluginState.objects.create(plugin_name="portfolio", enabled=False)
        self.assertNotIn("portfolio", {entry.name for entry in enabled_plugins()})
        state.enabled = True
        state.save(update_fields=["enabled", "updated_at"])
        self.assertIn("portfolio", {entry.name for entry in enabled_plugins()})

    def test_table_absent_fallback_keeps_all_plugins_enabled(self):
        with mock.patch.object(
            PluginState.objects, "filter", side_effect=DatabaseError("no table")
        ):
            self.assertEqual(disabled_plugin_names(), set())
            self.assertIn("blog", {entry.name for entry in enabled_plugins()})

    def test_plugins_enable_command_toggles_state(self):
        out = StringIO()
        call_command("plugins_enable", "blog", "--disable", stdout=out)
        self.assertEqual(
            PluginState.objects.get(plugin_name="blog").enabled,
            False,
        )
        self.assertIn("blog: disabled", out.getvalue())

        call_command("plugins_enable", "blog", stdout=StringIO())
        self.assertEqual(
            PluginState.objects.get(plugin_name="blog").enabled,
            True,
        )

    def test_plugins_list_reports_state(self):
        PluginState.objects.create(plugin_name="ecomm", enabled=False)
        out = StringIO()
        call_command("plugins_list", stdout=out)
        text = out.getvalue()
        self.assertIn("learning", text)
        self.assertIn("(disabled)", text)

    def test_plugin_states_are_registered_in_admin(self):
        self.assertTrue(admin.site.is_registered(PluginState))
        self.assertEqual(set(PLUGINS), {"learning", "ecomm", "blog", "portfolio"})