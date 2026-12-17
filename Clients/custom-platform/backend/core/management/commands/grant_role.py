"""Assign or revoke a seeded role group — the one role-writing surface.

Usage::

    manage.py grant_role editor@example.com moderator
    manage.py grant_role editor@example.com moderator --revoke

Roles are Django groups (Author / Editor / Moderator) seeded by
``seed_plugin_roles``; ``core.permissions`` is the single checker that reads
them, so this command never writes permissions directly. The dormant
``ca_user_role`` table in the email service is deliberately not touched: the
register's C2 decision records Django groups as the one role concept.
"""
from __future__ import annotations

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError

from core.permissions import ROLE_GROUPS


class Command(BaseCommand):
    help = "Grant or revoke a role group for one user (idempotent)."

    def add_arguments(self, parser) -> None:
        parser.add_argument("email", help="Email address of the account to update.")
        parser.add_argument("role", help=f"Role to grant ({', '.join(ROLE_GROUPS)}).")
        parser.add_argument(
            "--revoke",
            action="store_true",
            help="Remove the role instead of granting it.",
        )

    def handle(self, *args, **options) -> None:
        email: str = options["email"].strip()
        role: str = options["role"].strip()
        revoke: bool = options["revoke"]

        if role not in ROLE_GROUPS:
            raise CommandError(
                f"Unknown role {role!r}. Choose one of: {', '.join(ROLE_GROUPS)}."
            )

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist as exc:
            raise CommandError(f"No account found for {email!r}.") from exc

        group, _created = Group.objects.get_or_create(name=role)
        in_group = user.groups.filter(pk=group.pk).exists()

        if revoke:
            if not in_group:
                self.stdout.write(f"{email} does not hold {role} — nothing to revoke.")
                return
            user.groups.remove(group)
            self.stdout.write(self.style.SUCCESS(f"Revoked {role} from {email}."))
            return

        if in_group:
            self.stdout.write(f"{email} already holds {role} — nothing to grant.")
            return
        user.groups.add(group)
        self.stdout.write(self.style.SUCCESS(f"Granted {role} to {email}."))