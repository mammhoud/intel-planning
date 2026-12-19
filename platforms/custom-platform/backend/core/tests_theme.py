"""Tests for the shared Operit palette, logo and admin registrations."""

from __future__ import annotations

from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.contrib.auth.models import Group
from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, TestCase

from apps.chat.models import ChatAttachment, ChatMessage, Conversation
from apps.domain.contrib.models import Corporate
from apps.domain.handlers.models.manage_company import Department, Organization
from apps.domain.models import Person, Team, TeamMembership, Workspace
from core.models import PluginState
from core.theme import PALETTE, TOKEN_MAP, UNFOLD_SITE_LOGO, unfold_colors

#: ``backend/core/tests_theme.py`` → ``custom-platform/`` (three parents up).
_PRODUCT_ROOT = Path(__file__).resolve().parent.parent.parent


class ThemeContractTests(SimpleTestCase):
    def test_unfold_settings_use_shared_palette(self):
        unfold = settings.UNFOLD
        self.assertEqual(unfold["SITE_LOGO"], UNFOLD_SITE_LOGO)
        colors = unfold["COLORS"]
        self.assertEqual(colors["base"]["50"], PALETTE["paper"])
        self.assertEqual(colors["base"]["900"], PALETTE["ink"])
        self.assertEqual(colors["primary"]["500"], PALETTE["link"])
        self.assertEqual(colors["primary"]["600"], PALETTE["link_dark"])
        self.assertEqual(colors, unfold_colors())

    def test_token_map_covers_shared_palette_keys(self):
        self.assertEqual(TOKEN_MAP["--op-paper"], "paper")
        self.assertEqual(TOKEN_MAP["--op-ink"], "ink")
        self.assertEqual(TOKEN_MAP["--op-link"], "link")
        for key in TOKEN_MAP.values():
            self.assertIn(key, PALETTE)

    def test_operit_logo_resolves_through_staticfiles(self):
        found = finders.find("branding/operit/formints-logo-enhanced.svg")
        self.assertTrue(found)
        path = Path(found)
        self.assertTrue(path.exists())
        self.assertIn("Operit", path.read_text(encoding="utf-8"))

    def test_admin_theme_css_matches_operit_tokens(self):
        theme_css = _PRODUCT_ROOT / "assets/static/css/admin_theme.css"
        css = theme_css.read_text(encoding="utf-8")
        for key in ("paper", "ink", "line", "link", "live"):
            self.assertIn(PALETTE[key].lower(), css.lower())
        self.assertNotIn("#173b5c", css.lower())
        self.assertNotIn("#f26a21", css.lower())

    def test_globals_css_documents_shared_token_names(self):
        css_path = _PRODUCT_ROOT / "frontend/src/styles/globals.css"
        css = css_path.read_text(encoding="utf-8")
        for token in TOKEN_MAP:
            self.assertIn(token, css)


class AdminRegistrationTests(TestCase):
    def test_domain_and_core_models_are_registered_with_unfold_admin(self):
        models = [
            Workspace,
            Person,
            Team,
            TeamMembership,
            Organization,
            Corporate,
            Department,
            PluginState,
            Group,
        ]
        for model in models:
            self.assertTrue(
                admin.site.is_registered(model), f"{model.__name__} not registered"
            )

    def test_chat_models_are_registered(self):
        for model in (Conversation, ChatMessage, ChatAttachment):
            self.assertTrue(
                admin.site.is_registered(model), f"{model.__name__} not registered"
            )