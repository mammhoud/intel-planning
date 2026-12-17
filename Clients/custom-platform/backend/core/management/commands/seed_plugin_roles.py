"""``seed_plugin_roles`` — idempotent seeding of the plugin role groups.

Creates the groups ``core.permissions.ROLE_GROUPS`` expects
(``Author`` / ``Editor`` / ``Moderator``) and attaches the Django
permissions declared in ``ACTION_PERMISSIONS`` (including the custom
``blog.publish_article`` / ``blog.moderate_article`` from the Article
migration), so ``can()`` resolves through *both* the role and the
permission path on a fresh database.

Safe to run repeatedly — groups are get_or_create'd, permissions re-attached.
"""

from __future__ import annotations

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from core.permissions import ACTION_PERMISSIONS, ROLE_GROUPS

# Which seeded role receives which action's permission.
GROUP_ACTIONS: dict[str, tuple[str, ...]] = {
    "Author": (
        "article.add",
        "article.change",
        "article.change.own",
        "article.view",
        "portfolio.add",
        "portfolio.change",
        "portfolio.view",
        "course.view",
        "product.view",
    ),
    "Editor": (
        "article.add",
        "article.change",
        "article.publish",
        "article.view",
        "portfolio.add",
        "portfolio.change",
        "portfolio.publish",
        "portfolio.view",
        "course.manage",
        "enrollment.manage",
        "order.view",
        "product.view",
    ),
    "Moderator": tuple(ACTION_PERMISSIONS.keys()),
}


class Command(BaseCommand):
    help = "Seed Author/Editor/Moderator groups and attach plugin permissions."

    def handle(self, *args, **options):
        created_total = 0
        attached_total = 0
        missing: list[str] = []

        for role in ROLE_GROUPS:
            group, created = Group.objects.get_or_create(name=role)
            created_total += int(created)
            actions = GROUP_ACTIONS.get(role, ())
            permissions = []
            for action in actions:
                dotted = ACTION_PERMISSIONS.get(action)
                if not dotted:
                    continue
                # ACTION_PERMISSIONS values are "<app_label>.<codename>" —
                # Permission.codename stores ONLY the part after the dot (the
                # app label lives on the related ContentType), so split before
                # querying or every lookup misses.
                app_label, _, perm_codename = dotted.rpartition(".")
                perm = Permission.objects.filter(
                    codename=perm_codename, content_type__app_label=app_label
                ).first()
                if perm is None:
                    missing.append(f"{action} ({dotted})")
                    continue
                permissions.append(perm)
            before = set(group.permissions.all())
            group.permissions.set(before.union(permissions))
            attached_total += len(set(group.permissions.all()) - before)

        self.stdout.write(
            self.style.SUCCESS(
                f"Roles ready — {created_total} group(s) created, "
                f"{attached_total} permission(s) attached."
            )
        )
        if missing:
            self.stdout.write(
                self.style.WARNING(
                    "Missing permissions (run makemigrations/migrate first): "
                    + ", ".join(sorted(set(missing)))
                )
            )
