"""Tests for the shared core management commands."""

from __future__ import annotations

from io import StringIO

from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from apps.content.models import Product
from plugins.ecomm.models import Cart, CartItem

User = get_user_model()


class SeedE2EUserCommandTests(TestCase):
    email = "playwright@example.test"

    @classmethod
    def setUpTestData(cls):
        cls.product = Product.objects.create(
            title="Signalroom", slug="signalroom", price="58.00", currency="USD"
        )

    def _run(self, **overrides):
        options = {
            "email": self.email,
            "password": "first-password-123",
            "username": None,
            "force": True,
            "verbosity": 0,
            "stdout": StringIO(),
            "stderr": StringIO(),
        }
        options.update(overrides)
        call_command("seed_e2e_user", **options)

    def test_creates_a_verified_primary_account(self):
        self._run()

        user = User.objects.get(email=self.email)
        self.assertTrue(user.check_password("first-password-123"))
        self.assertTrue(user.is_active)
        address = EmailAddress.objects.get(user=user, email=self.email)
        self.assertTrue(address.verified)
        self.assertTrue(address.primary)

    def test_is_idempotent_and_resets_the_password(self):
        self._run()
        self._run(password="second-password-456")

        self.assertEqual(User.objects.filter(email=self.email).count(), 1)
        self.assertEqual(EmailAddress.objects.filter(email=self.email).count(), 1)
        user = User.objects.get(email=self.email)
        self.assertTrue(user.check_password("second-password-456"))

    def test_refreshes_the_account_cart_so_runs_are_hermetic(self):
        """A cart left by an interrupted run must not leak into the next one.

        The "guest cart merges into the account" browser spec asserts the
        merged quantity, so a leftover line makes it observe (2) instead of
        (1). Refreshing the seeded account therefore also clears its cart.
        """
        self._run()
        user = User.objects.get(email=self.email)
        cart, _ = Cart.objects.get_or_create(user=user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=3)

        self._run(password="second-password-456")

        self.assertEqual(User.objects.filter(email=self.email).count(), 1)
        self.assertEqual(Cart.objects.filter(user=user).count(), 0)
        self.assertEqual(CartItem.objects.count(), 0)
        self.assertTrue(EmailAddress.objects.get(user=user).verified)

    def test_updates_an_existing_account_found_by_email_case_insensitively(self):
        user = User.objects.create_user(
            username="existing-playwright",
            email=self.email.upper(),
            password="old-password",
        )
        EmailAddress.objects.create(
            user=user,
            email=self.email.upper(),
            verified=False,
            primary=True,
        )

        self._run(password="new-password-789", username="existing-playwright")

        self.assertEqual(User.objects.count(), 1)
        user.refresh_from_db()
        self.assertEqual(user.email, self.email)
        self.assertTrue(user.check_password("new-password-789"))
        self.assertEqual(EmailAddress.objects.filter(user=user).count(), 1)
        self.assertTrue(EmailAddress.objects.get(user=user).verified)
        self.assertTrue(EmailAddress.objects.get(user=user).primary)

    def test_rejects_a_username_owned_by_another_account(self):
        User.objects.create_user(
            username="taken",
            email="taken@example.test",
            password="password-123",
        )

        with self.assertRaises(CommandError):
            self._run(username="taken")

    def test_requires_a_password(self):
        with self.assertRaises(CommandError):
            self._run(password="")

    @override_settings(DEBUG=False)
    def test_refuses_without_force_when_debug_is_off(self):
        with self.assertRaises(CommandError):
            self._run(force=False)


class RoleLayerTests(TestCase):
    """The C2 role layer: one checker, one writer, Django groups.

    ``core.permissions`` resolves every role question over Django groups and
    ``manage.py grant_role`` is the only surface that writes them, so the
    deprecated ``ca_user_role`` table stays untouched.
    """

    def setUp(self):
        from django.contrib.auth.models import Group

        self.author = User.objects.create_user(
            username="author", email="author@example.test", password="password-123"
        )
        self.editor = User.objects.create_user(
            username="editor", email="editor@example.test", password="password-123"
        )
        self.member = User.objects.create_user(
            username="member", email="member@example.test", password="password-123"
        )
        self.moderator = User.objects.create_user(
            username="moderator", email="moderator@example.test", password="password-123"
        )
        self.groups = {
            name: Group.objects.create(name=name) for name in ("Author", "Editor", "Moderator")
        }
        self.author.groups.add(self.groups["Author"])
        self.editor.groups.add(self.groups["Editor"])
        self.moderator.groups.add(self.groups["Moderator"])

    def test_user_has_role_and_hierarchy(self):
        from core.permissions import highest_role, user_has_role

        self.assertTrue(user_has_role(self.author, "author"))
        self.assertFalse(user_has_role(self.author, "moderator"))
        self.assertFalse(user_has_role(self.member, "author"))
        self.assertFalse(user_has_role(None, "moderator"))

        self.assertEqual(highest_role(self.author), "Author")
        self.assertEqual(highest_role(self.editor), "Editor")
        self.assertEqual(highest_role(self.moderator), "Moderator")
        self.assertIsNone(highest_role(self.member))

    def test_can_resolves_actions_over_groups(self):
        from core.permissions import can

        self.assertTrue(can(self.author, "article.add"))
        self.assertTrue(can(self.editor, "article.publish"))
        self.assertFalse(can(self.author, "article.publish"))
        self.assertFalse(can(self.member, "article.add"))
        self.assertFalse(can(None, "article.add"))

        # Public reads stay public; moderation needs the Moderator role.
        self.assertTrue(can(None, "course.view"))
        self.assertTrue(can(self.moderator, "article.moderate"))
        self.assertFalse(can(self.editor, "article.moderate"))

    def test_grant_role_writes_groups_only(self):
        from django.contrib.auth.models import Group

        from core.management.commands.grant_role import Command  # noqa: F401 — importability
        from apps.domain.services.email.models import UserRole  # noqa: PLC0415

        call_command("grant_role", "member@example.test", "Moderator", verbosity=0)
        self.member.refresh_from_db()
        self.assertTrue(self.member.groups.filter(name="Moderator").exists())
        self.assertEqual(Group.objects.filter(name="Moderator").count(), 1)
        # The deprecated role table is never written by the grant path.
        self.assertEqual(UserRole.objects.count(), 0)

        # Idempotent, and revocable.
        call_command("grant_role", "member@example.test", "Moderator", verbosity=0)
        call_command("grant_role", "member@example.test", "Editor", verbosity=0)
        self.assertEqual(
            sorted(self.member.groups.values_list("name", flat=True)),
            ["Editor", "Moderator"],
        )
        call_command("grant_role", "member@example.test", "Moderator", "--revoke", verbosity=0)
        self.member.refresh_from_db()
        self.assertEqual(list(self.member.groups.values_list("name", flat=True)), ["Editor"])
        self.assertEqual(UserRole.objects.count(), 0)

    def test_grant_role_rejects_unknown_role_and_user(self):
        with self.assertRaises(CommandError):
            call_command("grant_role", "member@example.test", "Wizard", verbosity=0)
        with self.assertRaises(CommandError):
            call_command("grant_role", "nobody@example.test", "Editor", verbosity=0)
