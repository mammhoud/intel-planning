"""
Tests for Inertia routes — verify they return Inertia JSON responses
with X-Inertia header and shared props.
"""

from django.test import TestCase, Client
from django.contrib.auth import get_user_model

User = get_user_model()


class InertiaRoutesTest(TestCase):
    """Inertia routes return Inertia JSON responses."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser", email="test@example.com", password="testpass123"
        )
        self.client.force_login(self.user)

    def test_dashboard_returns_inertia(self):
        """The dashboard route returns Inertia JSON with X-Inertia header."""
        response = self.client.get("/app/dashboard/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["X-Inertia"], "true")
        self.assertEqual(response["Content-Type"], "application/json")

        data = response.json()
        self.assertEqual(data["component"], "Dashboard")
        self.assertIn("version", data)
        self.assertIn("props", data)

        # Shared props must be present
        props = data["props"]
        for key in ["appName", "authUser", "flashStatus", "csrfToken", "version"]:
            self.assertIn(key, props, f"Missing shared prop: {key}")

        # authUser must reflect the logged-in user
        self.assertIsNotNone(props["authUser"])
        self.assertEqual(props["authUser"]["username"], "testuser")

    def test_products_returns_inertia(self):
        """The products route returns Inertia JSON."""
        response = self.client.get("/app/products/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["X-Inertia"], "true")
        data = response.json()
        self.assertEqual(data["component"], "Products")

    def test_settings_returns_inertia(self):
        """The settings route returns Inertia JSON."""
        response = self.client.get("/app/settings/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["X-Inertia"], "true")
        data = response.json()
        self.assertEqual(data["component"], "Settings")

    def test_reports_returns_inertia(self):
        """The reports route returns Inertia JSON."""
        response = self.client.get("/app/reports/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["X-Inertia"], "true")
        data = response.json()
        self.assertEqual(data["component"], "Reports")

    def test_inertia_route_requires_auth(self):
        """Unauthenticated users are redirected on Inertia routes."""
        self.client.logout()
        response = self.client.get("/app/dashboard/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 302)
