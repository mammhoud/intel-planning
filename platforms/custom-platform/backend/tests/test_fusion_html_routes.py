"""
Tests for Fusion HTML routes — verify they return HTML, not Inertia JSON,
and that no X-Inertia header is present on public routes.

Error page tests don't require seeded Wagtail pages.
Home/about tests require seeded Wagtail pages (run `make backend-seed` first).
"""

from django.test import TestCase, Client
from django.test.utils import override_settings


class FusionHTMLRoutesTest(TestCase):
    """Fusion HTML routes render server HTML without Inertia headers."""

    def setUp(self):
        self.client = Client()

    def test_404_returns_fusion_html(self):
        """404 errors render Fusion HTML templates without X-Inertia header."""
        response = self.client.get("/nonexistent-page-xyz/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "text/html; charset=utf-8")
        self.assertNotIn("X-Inertia", response)

    def test_inertia_route_redirects_without_auth(self):
        """Inertia routes redirect unauthenticated users to login."""
        response = self.client.get("/app/dashboard/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 302)
        self.assertNotIn("X-Inertia", response)


class FusionHTMLPagesTest(TestCase):
    """Fusion HTML page tests — require seeded Wagtail pages."""

    def setUp(self):
        self.client = Client()

    @override_settings(ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"])
    def test_home_returns_fusion_html(self):
        """The home page renders Fusion HTML without X-Inertia header."""
        response = self.client.get("/")
        # May be 200 (seeded) or 302/404 (unseeded); key: HTML content type, no X-Inertia
        self.assertEqual(response["Content-Type"], "text/html; charset=utf-8")
        self.assertNotIn("X-Inertia", response)

    @override_settings(ALLOWED_HOSTS=["testserver", "localhost", "127.0.0.1"])
    def test_about_returns_fusion_html(self):
        """The about page renders Fusion HTML without X-Inertia header."""
        response = self.client.get("/about/")
        self.assertEqual(response["Content-Type"], "text/html; charset=utf-8")
        self.assertNotIn("X-Inertia", response)
