"""AuthEmailTemplate — reconstructed from emails.py/wagtail_hooks.py usage.

The original snippet model source and migrations are missing from this
checkout; the field set (``template_type``, ``subject``, ``body_html``,
``body_text``, ``is_active``) is taken from the call sites in
``apps/pages/accounts/emails.py`` and its admin viewset config.
"""

from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _


class AuthEmailTemplate(models.Model):
    """Admin-editable auth transactional email template."""

    TEMPLATE_TYPES = [
        ("registration_confirmation", _("Registration confirmation")),
        ("signin_success", _("Sign-in success")),
        ("password_reset", _("Password reset")),
        ("email_verification", _("Email verification")),
        ("invite", _("Invitation")),
    ]

    template_type = models.CharField(
        max_length=100, choices=TEMPLATE_TYPES, db_index=True,
        verbose_name=_("Template Type"),
    )
    subject = models.CharField(max_length=255, verbose_name=_("Subject"))
    body_html = models.TextField(blank=True, default="", verbose_name=_("HTML Body"))
    body_text = models.TextField(blank=True, default="", verbose_name=_("Text Body"))
    is_active = models.BooleanField(default=True, verbose_name=_("Active"))

    class Meta:
        verbose_name = _("Auth Email Template")
        verbose_name_plural = _("Auth Email Templates")
        ordering = ["template_type"]

    def __str__(self) -> str:
        return f"{self.get_template_type_display()} — {self.subject}"
