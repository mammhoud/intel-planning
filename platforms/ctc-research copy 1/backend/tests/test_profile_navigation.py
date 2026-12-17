"""Regression coverage for the authenticated profile navigation contract."""

from pathlib import Path

from django.test import SimpleTestCase, override_settings
from django.urls import resolve, reverse

_BACKEND_DIR = Path(__file__).resolve().parents[1]
_PROJECT_DIR = _BACKEND_DIR.parent


@override_settings(ROOT_URLCONF="tests.urls")
class ProfileNavigationContractTests(SimpleTestCase):
    """Keep profile navigation and password actions on real routes."""

    def test_sidebar_routes_resolve_under_legacy_fusion_namespace(self):
        expected = {
            "handlers:dashboard": "/profile/dashboard/",
            "handlers:profile": "/profile/profile/",
            "handlers:courses": "/profile/courses/",
            "handlers:certifications": "/profile/certifications/",
            "handlers:settings": "/profile/settings/",
            "handlers:change_password": "/profile/settings/change-password/",
        }
        for name, path in expected.items():
            with self.subTest(name=name):
                self.assertEqual(reverse(name), path)

    def test_password_action_is_handled_by_settings_view(self):
        resolved = resolve("/profile/settings/change-password/")
        self.assertEqual(resolved.url_name, "change_password")
        self.assertEqual(resolved.func.view_class.__name__, "SettingsView")

    def test_sidebar_uses_events_and_security_choices(self):
        navigation = (
            _PROJECT_DIR
            / "assets"
            / "templates"
            / "profile"
            / "profile"
            / "partials"
            / "nav-menu.html"
        ).read_text()
        for label in ("Dashboard", "Registrations", "Settings", "Change password"):
            with self.subTest(label=label):
                self.assertIn(label, navigation)
        self.assertIn("Privacy, security & preferences", navigation)
        # The LMS panels are gone: no course/certificate entries survive.
        for removed in ("Courses", "Certificates", "Enrollments & progress"):
            with self.subTest(removed=removed):
                self.assertNotIn(removed, navigation)

    def test_frontend_profile_keeps_learning_routes(self):
        """The LMS is retained in this product, so the profile links to it.

        ``/courses/``, ``/profile/courses/`` and ``/profile/certifications/``
        are live routes again; only the account surfaces are asserted here so
        the check stays about the profile shell contract rather than the LMS
        panels themselves.
        """
        profile_page = (
            _PROJECT_DIR / "frontend" / "src" / "pages" / "profile.astro"
        ).read_text()
        for path in (
            "/profile/settings/",
            "/accounts/password/change/",
        ):
            with self.subTest(path=path):
                self.assertIn(path, profile_page)
        # The learning entry points the LMS ships must not be stripped from
        # the profile shell.
        for path in (
            "/profile/courses/",
            "/courses/",
        ):
            with self.subTest(path=path):
                self.assertIn(path, profile_page)
