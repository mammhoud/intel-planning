"""Create or refresh the verified account used by authenticated Playwright tests.

The browser suite signs in through allauth's email login, and this project
requires a verified email address. Signing up manually in a fresh database
therefore needs a confirmation link before the suite can run. This command
closes that gap:

    E2E_USER_EMAIL=e2e@example.test E2E_USER_PASSWORD='local-only-password' \
        python manage.py seed_e2e_user

It is idempotent: an existing account is found by email (or username), its
password is reset to the supplied value, and the email address is marked
primary + verified. It never prints the password.

Pass ``--force`` when DEBUG is off; a known test password should not silently
be installed on a production database.
"""

from __future__ import annotations

import os

from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import transaction


class Command(BaseCommand):
    help = "Create or refresh a verified account for the authenticated Playwright suite."

    def add_arguments(self, parser):
        parser.add_argument(
            "--email",
            default=os.environ.get("E2E_USER_EMAIL"),
            help="Account email (default: E2E_USER_EMAIL).",
        )
        parser.add_argument(
            "--password",
            default=os.environ.get("E2E_USER_PASSWORD"),
            help="Account password (default: E2E_USER_PASSWORD; never echoed).",
        )
        parser.add_argument(
            "--username",
            default=None,
            help="Optional username for a newly created account (default: the email).",
        )
        parser.add_argument(
            "--role",
            default=os.environ.get("E2E_USER_ROLE"),
            help="Optional seeded role group (e.g. Editor) to grant this account.",
        )
        parser.add_argument(
            "--instructor-of",
            default=os.environ.get("E2E_USER_INSTRUCTOR_OF"),
            help=(
                "Course slug this account should teach (sets Course.instructor). "
                "Used by the Playwright teaching/role matrix (PL-138)."
            ),
        )
        parser.add_argument(
            "--enroll-in",
            default=os.environ.get("E2E_USER_ENROLL_IN"),
            help=(
                "Course slug to enroll this account in (active enrollment) so the "
                "chat/lesson surfaces have an entitled learner (PL-138)."
            ),
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Allow the command when DEBUG is off.",
        )

    @staticmethod
    def _reset_cart(user) -> int:
        """Delete the account's cart so a suite run starts from an empty cart."""
        try:
            from plugins.ecomm.models import Cart
        except Exception:  # pragma: no cover - ecomm plugin not installed
            return 0
        deleted, _ = Cart.objects.filter(user=user).delete()
        return deleted

    def handle(self, *args, **options):
        email = (options.get("email") or "").strip()
        password = options.get("password") or ""
        username = (options.get("username") or "").strip() or None

        if not settings.DEBUG and not options.get("force"):
            raise CommandError(
                "Refusing to install a known test password with DEBUG off. "
                "Pass --force if this is a deliberate test environment."
            )

        if not email:
            raise CommandError(
                "Set E2E_USER_EMAIL or pass --email. The browser suite expects "
                "E2E_USER_EMAIL / E2E_USER_PASSWORD."
            )
        try:
            validate_email(email)
        except ValidationError as exc:
            raise CommandError(f"Invalid email address: {email}") from exc
        if not password:
            raise CommandError(
                "Set E2E_USER_PASSWORD or pass --password (it is never echoed)."
            )

        User = get_user_model()
        with transaction.atomic():
            user = User.objects.filter(email__iexact=email).order_by("pk").first()
            if user is None and username:
                candidate = User.objects.filter(username=username).first()
                if candidate is not None and candidate.email and (
                    candidate.email.lower() != email.lower()
                ):
                    raise CommandError(
                        f"Username {username!r} already belongs to another account."
                    )
                user = candidate

            created = user is None
            if created:
                user = User(username=username or email, email=email)

            if username and user.username != username:
                conflict = User.objects.filter(username=username).exclude(pk=user.pk)
                if conflict.exists():
                    raise CommandError(
                        f"Username {username!r} already belongs to another account."
                    )
                user.username = username

            user.email = email
            user.is_active = True
            if created:
                user.first_name = "E2E"
                user.last_name = "User"
            user.set_password(password)
            user.save()

            # Allauth owns the primary/verified flags; an unverified address
            # makes the account unusable even though the password is correct.
            address = (
                EmailAddress.objects.filter(user=user, email__iexact=email)
                .order_by("pk")
                .first()
            )
            EmailAddress.objects.filter(user=user).exclude(pk=address.pk if address else 0).update(
                primary=False
            )
            if address is None:
                address = EmailAddress(user=user, email=email)
            address.email = email
            address.verified = True
            address.primary = True
            address.save()

            role = (options.get("role") or "").strip()
            if role:
                from django.contrib.auth.models import Group

                group, _group_created = Group.objects.get_or_create(name=f"{role} Group")
                user.groups.add(group)

            # A cart left behind by an interrupted run makes the "guest cart
            # merges into the account" spec assert a merged quantity of 2
            # instead of 1. The command refreshes the account for the whole
            # suite, so it resets the account's cart lines too — deleting the
            # Cart cascades to its items, and the spec re-seeds what it needs.
            self._reset_cart(user)

        # ── PL-138 role matrix wiring ────────────────────────────────────
        instructor_slug = (options.get("instructor_of") or "").strip()
        if instructor_slug:
            self._assign_instructor(user, instructor_slug)
        enroll_slug = (options.get("enroll_in") or "").strip()
        if enroll_slug:
            self._enroll(user, enroll_slug)

        action = "Created" if created else "Updated"
        self.stdout.write(
            self.style.SUCCESS(
                f"{action} verified E2E user {email} (id={user.pk}). "
                "Set E2E_USER_EMAIL and E2E_USER_PASSWORD for Playwright."
            )
        )

    def _assign_instructor(self, user, slug: str) -> None:
        """Make the seeded account the instructor of a course (PL-138)."""
        from plugins.learning.models import Course

        course = Course.objects.filter(slug=slug).first()
        if course is None:
            self.stderr.write(
                self.style.WARNING(
                    f"--instructor-of {slug!r}: no course with that slug yet"
                )
            )
            return
        course.instructor = user
        course.save(update_fields=["instructor"])
        self.stdout.write(
            self.style.SUCCESS(f"Set {user.email} as instructor of {slug!r}.")
        )

    def _enroll(self, user, slug: str) -> None:
        """Attach an active enrollment so the learner surfaces are reachable."""
        from plugins.learning.models import Course, Enrollment

        course = Course.objects.filter(slug=slug).first()
        if course is None:
            self.stderr.write(
                self.style.WARNING(f"--enroll-in {slug!r}: no course with that slug yet")
            )
            return
        enrollment, created = Enrollment.objects.get_or_create(
            user=user,
            course=course,
            defaults={"status": Enrollment.Status.ACTIVE},
        )
        if not created and enrollment.status == Enrollment.Status.CANCELLED:
            enrollment.status = Enrollment.Status.ACTIVE
            enrollment.save(update_fields=["status"])
        self.stdout.write(
            self.style.SUCCESS(
                f"{'Enrolled' if created else 'Ensured active enrollment for'} "
                f"{user.email} in {slug!r}."
            )
        )
