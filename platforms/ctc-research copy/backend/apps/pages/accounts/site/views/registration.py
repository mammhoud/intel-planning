"""Registration flow — reconstructed to the ``tests/test_invite_accept`` contract.

The original module is missing from this checkout. Behaviour below is rebuilt
from the regression tests and route comments:

* ``InviteAcceptView`` — ``/invite/<token>/``: valid unexpired token → consume
  it (single use) and 302-redirect to the register page with ``?email=``;
  unknown/expired token → 400 rendering ``registration/token_error.html``.
* ``RegisterView`` — registration form; on POST creates the user and assigns
  the invited role's Django groups (falling back to the default
  "Content Manager" group).
* ``CreatePasswordView`` / ``RegistrationSuccessView`` — the email-link
  companions (reversed as ``handlers:create-password`` /
  ``handlers:registration-success``).
* ``get_invited_role_for_email`` / ``role_to_group_names`` — role → group
  mapping helpers exercised directly by the tests.
"""

from __future__ import annotations

import logging

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.http import HttpRequest, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse
from django.utils.http import urlencode
from django.utils.translation import gettext_lazy as _
from django.views import View

from apps.domain.services.email.models import EmailLog

logger = logging.getLogger(__name__)

TOKEN_ERROR_TEMPLATE = "registration/token_error.html"
REGISTER_TEMPLATE = "registration/register_form.html"
CREATE_PASSWORD_TEMPLATE = "registration/create_password.html"
SUCCESS_TEMPLATE = "registration/success.html"

DEFAULT_GROUP_NAME = "Content Manager"

User = get_user_model()


# ── Role → group helpers (test contract) ─────────────────────────────
def role_to_group_names(role: str) -> list[str]:
    """Map an invited role string to Django group names.

    ``content_manager`` → ``["Content Manager"]``;
    ``instructor/manager`` → ``["Instructor", "Manager"]``;
    empty → ``[]``.
    """
    if not role:
        return []
    names: list[str] = []
    for part in str(role).split("/"):
        part = part.strip().replace("_", " ").strip()
        if part:
            names.append(" ".join(w.capitalize() for w in part.split()))
    return names


def get_invited_role_for_email(email: str) -> str:
    """Return the latest invitation role persisted for ``email`` ("" if none)."""
    if not email:
        return ""
    log = (
        EmailLog.objects.filter(recipient=email)
        .exclude(group_name="")
        .order_by("-timestamp")
        .first()
    )
    return log.group_name if log else ""


def _default_group_names() -> list[str]:
    return [DEFAULT_GROUP_NAME]


#: Role groups the registration flow assigns; created after migrations run.
STANDARD_GROUP_NAMES = (
    DEFAULT_GROUP_NAME,
    "Instructor",
    "Manager",
    "Supervisor",
)


def ensure_groups_exist() -> tuple[str, ...]:
    """Create the standard role groups (idempotent; called post-migrate)."""
    for name in STANDARD_GROUP_NAMES:
        Group.objects.get_or_create(name=name)
    return STANDARD_GROUP_NAMES


def _assign_groups(user, email: str) -> list[str]:
    """Assign invited-role groups (or the default) to ``user``; returns names."""
    role = get_invited_role_for_email(email)
    group_names = role_to_group_names(role) or _default_group_names()
    groups = []
    for name in group_names:
        group, _created = Group.objects.get_or_create(name=name)
        groups.append(group)
    if groups:
        user.groups.add(*groups)
    return group_names


def _register_url() -> str:
    """Account-creation URL — ``accounts:signup`` is the single flow."""
    for name in ("accounts:signup", "handlers:register-account", "accounts:register"):
        try:
            return reverse(name)
        except NoReverseMatch:
            continue
    return "/accounts/signup/"


# ── Views ────────────────────────────────────────────────────────────
class InviteAcceptView(View):
    """Landing view for invitation links (``/invite/<token>/``)."""

    def get(self, request: HttpRequest, token: str) -> HttpResponse:
        from django.utils import timezone

        log = EmailLog.objects.filter(invitation_token=token).first()
        now = timezone.now()
        if log is None or log.token_expires_at is None or log.token_expires_at < now:
            return render(
                request,
                TOKEN_ERROR_TEMPLATE,
                {"error": _("This invitation link is invalid or has expired.")},
                status=400,
            )

        recipient = log.recipient
        # Consume the token — invitations are single use.
        log.invitation_token = None
        log.token_expires_at = None
        log.save(update_fields=["invitation_token", "token_expires_at"])

        location = f"{_register_url()}?{urlencode({'email': recipient})}"
        return redirect(location)


class RegisterView(View):
    """Registration form (GET) and account creation (POST)."""

    template_name = REGISTER_TEMPLATE

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(
            request,
            self.template_name,
            {"email": request.GET.get("email", ""), "error": None},
        )

    def post(self, request: HttpRequest) -> HttpResponse:
        email = (request.POST.get("email") or "").strip().lower()
        full_name = (request.POST.get("full_name") or request.POST.get("name") or "").strip()

        if not email:
            return render(
                request,
                self.template_name,
                {"email": email, "error": _("Email is required.")},
                status=400,
            )

        if User.objects.filter(email=email).exists():
            return render(
                request,
                self.template_name,
                {"email": email, "error": _("An account with this email already exists.")},
                status=400,
            )

        name_parts = full_name.split(None, 1)
        user = User(
            email=email,
            first_name=name_parts[0] if name_parts else "",
            last_name=name_parts[1] if len(name_parts) > 1 else "",
            username=email,
        )
        user.set_unusable_password()
        user.save()

        group_names = _assign_groups(user, email)
        logger.info("registration: created user %s groups=%s", email, group_names)

        if request.headers.get("HX-Request") == "true":
            return HttpResponse(_("Registration successful."), status=200)
        return redirect(reverse("handlers:registration-success")
                        if _reverse_or_none("handlers:registration-success")
                        else _register_url())


def _reverse_or_none(name: str, **kwargs) -> str | None:
    from django.urls import NoReverseMatch

    try:
        return reverse(name, **kwargs)
    except NoReverseMatch:
        return None


class CreatePasswordView(View):
    """Set-password step from the registration confirmation email link."""

    template_name = CREATE_PASSWORD_TEMPLATE

    def get(self, request: HttpRequest, token: str) -> HttpResponse:
        return render(request, self.template_name, {"token": token, "error": None})

    def post(self, request: HttpRequest, token: str) -> HttpResponse:
        password = request.POST.get("password1") or ""
        if len(password) < 8:
            return render(
                request,
                self.template_name,
                {"token": token, "error": _("Password must be at least 8 characters.")},
                status=400,
            )
        # Token → user resolution lives in the domain register service, which
        # is missing from this checkout; surface a clear error instead.
        return render(
            request,
            self.template_name,
            {"token": token, "error": _("This password link is invalid or has expired.")},
            status=400,
        )


class RegistrationSuccessView(View):
    """Post-registration acknowledgement page."""

    template_name = SUCCESS_TEMPLATE

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {})
