"""Tests for the plugin-aware header account dropdown.

Covers: plugin gating (installed plugins only), authentication gating, that
entries route into the profile tabs, and that the panel is anchored to its
trigger with explicit inline positioning.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory, TestCase
from plugins.core.profile_modules import PLUGIN_PROFILE_MODULES, profile_modules

from apps.pages.management.commands.seed_pages import Command as SeedCommand
from core.catalogue import PLUGINS

User = get_user_model()


class ProfileModulesTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        # The rendered-header assertions below need the real Wagtail tree; the
        # header is built from navigation built from the seeded pages.
        SeedCommand().handle()

    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="u", email="u@example.com", password="pw-123456"
        )

    def request_for(self, user):
        request = self.factory.get("/")
        request.user = user
        return request

    # ── Gating ───────────────────────────────────────────────────────────

    def test_anonymous_user_gets_no_modules(self):
        self.assertEqual(profile_modules(self.request_for(AnonymousUser())), [])

    def test_request_without_user_gets_no_modules(self):
        request = self.factory.get("/")
        # No ``user`` attribute at all — must degrade, never raise.
        self.assertEqual(profile_modules(request), [])

    def test_only_installed_plugins_contribute(self):
        modules = profile_modules(self.request_for(self.user))
        for module in modules:
            self.assertIn(module["plugin"], PLUGINS)

    def test_every_configured_plugin_is_a_registered_plugin(self):
        """A typo'd key would silently contribute nothing — assert it's real."""
        for name in PLUGIN_PROFILE_MODULES:
            self.assertIn(name, PLUGINS, f"{name!r} is not a registered plugin")

    # ── Content ──────────────────────────────────────────────────────────

    def test_authenticated_user_gets_learning_and_blog_entries(self):
        modules = profile_modules(self.request_for(self.user))
        plugins_present = {m["plugin"] for m in modules}
        self.assertIn("learning", plugins_present)
        self.assertIn("blog", plugins_present)

    def test_entries_route_into_the_profile_tabs(self):
        """Plugin modules land on the profile surface it owns, not a new page."""
        hrefs = {m["href"] for m in profile_modules(self.request_for(self.user))}
        self.assertIn("/profile/settings/learning/", hrefs)
        self.assertIn("/profile/settings/blog/", hrefs)

    # ── API contract (the Astro road reads the same modules) ─────────────

    def test_auth_status_has_no_modules_without_a_session(self):
        payload = self.client.get("/apis/auth/status/").json()
        self.assertFalse(payload["authenticated"])
        self.assertEqual(payload["modules"], [])

    def test_auth_status_exposes_the_same_modules_as_the_header(self):
        """The Astro header loop reads /apis/auth/status/; it must not drift
        from the Django header's profile_modules() contract."""
        self.client.force_login(self.user)
        payload = self.client.get("/apis/auth/status/").json()
        self.assertTrue(payload["authenticated"])
        expected = [
            {
                "label": module["label"],
                "href": module["href"],
                "icon": module["icon"],
                "plugin": module["plugin"],
            }
            for module in profile_modules(self.request_for(self.user))
        ]
        self.assertEqual(payload["modules"], expected)
        # Exactly the modules this deployment's installed plugins contribute.
        plugins_present = {module["plugin"] for module in payload["modules"]}
        self.assertIn("learning", plugins_present)
        self.assertIn("blog", plugins_present)
        self.assertTrue(plugins_present <= set(PLUGINS))

    # ── Rendered header ──────────────────────────────────────────────────

    def test_header_has_no_module_links_for_anonymous(self):
        html = self.client.get("/").content.decode()
        self.assertNotIn("data-fusion-module=", html)

    def test_header_renders_module_links_for_authenticated(self):
        self.client.force_login(self.user)
        html = self.client.get("/").content.decode()
        self.assertIn('data-fusion-module="learning"', html)
        self.assertIn('data-fusion-module="blog"', html)

    def test_account_panel_is_anchored_to_its_trigger(self):
        html = self.client.get("/").content.decode()
        self.assertIn("data-fusion-account-menu", html)
        self.assertIn("data-fusion-account-panel", html)
        # Explicit positioning, not a prunable utility class.
        self.assertIn("top:calc(100% + .5rem)", html)
