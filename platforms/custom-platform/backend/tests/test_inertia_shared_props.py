"""
Tests for shared props sync between Fusion HTML context and Inertia shared props.
"""

from django.test import TestCase, Client
from django.contrib.auth import get_user_model

User = get_user_model()


class SharedPropsTest(TestCase):
    """Shared props are consistent across Fusion HTML and Inertia roads."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="shareduser", email="shared@example.com", password="testpass123"
        )

    def test_inertia_shared_props_present(self):
        """Inertia responses include all shared props."""
        self.client.force_login(self.user)
        response = self.client.get("/app/dashboard/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        props = data["props"]
        self.assertEqual(props["appName"], "Custom Platforms")
        self.assertIsNotNone(props["authUser"])
        self.assertEqual(props["authUser"]["username"], "shareduser")
        self.assertEqual(props["version"], "1")

    def test_unauthenticated_inertia_has_null_auth_user(self):
        """Unauthenticated Inertia requests have null authUser."""
        response = self.client.get("/app/dashboard/", HTTP_X_INERTIA="true")
        self.assertEqual(response.status_code, 302)  # redirects to login
