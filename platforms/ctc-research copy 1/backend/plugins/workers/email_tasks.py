"""Email background tasks for Operit Custom Platform Research.

Uses ``@task`` from ``django_fusion.tasks`` for broker-agnostic enqueue.
"""

from __future__ import annotations

import logging

from django_fusion.tasks import task

logger = logging.getLogger(__name__)


@task(queue="email", max_retries=3)
def send_password_reset(user_id: int):
    """Send a password reset email to a user.

    Thin wrapper around Django's built-in password reset forms.
    Typically called from a signal or admin action.
    """
    from django.conf import settings
    from django.contrib.auth import get_user_model
    from django.contrib.auth.forms import PasswordResetForm
    from django.contrib.auth.tokens import default_token_generator

    User = get_user_model()
    user = User.objects.filter(id=user_id, is_active=True).first()
    if user is None:
        logger.warning("User %d not found or inactive — skipping password reset.", user_id)
        return

    form = PasswordResetForm({"email": user.email})
    if form.is_valid():
        form.save(
            request=None,
            from_email=settings.DEFAULT_FROM_EMAIL,
            email_template_name="registration/password_reset_email.html",
        )
        logger.info("Password reset email sent to %s.", user.email)
    else:
        logger.warning("Invalid email for password reset: %s", user.email)
