"""Auth views — thin django-allauth wrapper views (reconstructed shells).

The original custom auth views are missing from this checkout; each wrapper
subclasses the corresponding allauth view so the account routes keep the
project's view names while falling back to the allauth package templates
(see ``assets/templates/allauth.md`` for the override map).
"""

from __future__ import annotations

from allauth.account.views import (
    EmailVerificationSentView as VerificationSentViewBase,
    LoginView as AllauthLoginViewBase,
    PasswordResetFromKeyView,
    PasswordResetView,
    SignupView,
)

from django.views.generic import TemplateView


class AllauthLoginView(AllauthLoginViewBase):
    """Canonical login view (allauth defaults)."""


class AllauthSignupView(SignupView):
    """Canonical signup view.

    Allauth owns the form/password flow; the invited role (persisted on the
    invitation ``EmailLog``) is applied afterwards as Django groups so the
    new account lands in the groups the inviter chose, falling back to the
    default group when there is no invitation.
    """

    def form_valid(self, form):
        response = super().form_valid(form)
        # allauth creates the user inside ``form.save()``; ``self.user`` is set
        # by the base ``form_valid`` in newer releases, ``form.user`` only in
        # some. Resolve from the email that was just registered.
        user = getattr(self, "user", None) or getattr(form, "user", None)
        email = (getattr(form, "cleaned_data", {}).get("email") or "").strip().lower()
        if user is None and email:
            from django.contrib.auth import get_user_model

            user = get_user_model().objects.filter(email__iexact=email).first()
        if user is not None:
            email = (getattr(user, "email", "") or email).strip().lower()
            from apps.pages.accounts.site.views.registration import _assign_groups

            _assign_groups(user, email)
        return response


class AllauthPasswordResetView(PasswordResetView):
    """Password reset request view (allauth defaults)."""


class AllauthPasswordResetFromKeyView(PasswordResetFromKeyView):
    """Password reset from key view (allauth defaults)."""


class VerificationSentView(VerificationSentViewBase):
    """Email verification sent view (allauth ``EmailVerificationSentView``)."""


class ActivationSentView(TemplateView):
    """Activation-sent acknowledgement page.

    The original allauth activation companion view is not present in the
    installed allauth; this renders a simple acknowledgement page.
    """

    template_name = "account/verification_sent.html"
