"""Wagtail snippet for admin-editable course certificate templates."""

import os

from django.conf import settings
from django.db import models
from django.template.loader import render_to_string
from django.utils.translation import gettext_lazy as _

import colorfield.fields
import wagtail.fields


class AbstractCertificationTemplate(models.Model):
    """Certificate template schema reconstructed from migrations/0001_initial.py.

    The original base class lived in ``django_fusion.models.certification``,
    which is absent from the installed django-fusion in this checkout.
    """

    name = models.CharField(
        max_length=255, verbose_name=_("Template Name"),
        help_text=_("Internal name for this certificate template."),
    )
    organization_name = models.CharField(
        max_length=255, default="STRUCTA RESEARCH HUB", verbose_name=_("Organization Name"),
        help_text=_("Displayed at the top of the certificate."),
    )
    certificate_title = models.CharField(
        max_length=255, default="CERTIFICATE OF ATTENDANCE", verbose_name=_("Certificate Title")
    )
    footer_text = models.CharField(
        max_length=255, default="STRUCTA CENTER TEAM", verbose_name=_("Footer Text"),
        help_text=_("Text displayed at the bottom of the certificate."),
    )
    body_text = models.CharField(
        max_length=500,
        default="has successfully attended and completed the training course titled:",
        verbose_name=_("Body Text"),
        help_text=_("Text between recipient name and course title."),
    )
    certifies_text = models.CharField(
        max_length=255, default="This certifies that:", verbose_name=_("Certifies Text")
    )
    border_color = colorfield.fields.ColorField(
        default="#2c3e50", max_length=25, image_field=None, samples=None,
        verbose_name=_("Border Color"),
        help_text=_("Main border and header/footer line color."),
    )
    accent_color = colorfield.fields.ColorField(
        default="#3498db", max_length=25, image_field=None, samples=None,
        verbose_name=_("Accent Color"),
        help_text=_("Organization name and corner decoration color."),
    )
    text_color = colorfield.fields.ColorField(
        default="#333333", max_length=25, image_field=None, samples=None,
        verbose_name=_("Text Color"),
        help_text=_("Default text color in the certificate body."),
    )
    custom_template = models.FileField(
        upload_to="certifications/templates/", blank=True, null=True,
        verbose_name=_("Custom HTML Template"),
        help_text=_("Upload a custom HTML template. If blank, uses the default cert.html fallback at BASE_DIR."),
    )
    custom_css = models.TextField(
        blank=True, default="", verbose_name=_("Custom CSS"),
        help_text=_("Additional CSS injected into the certificate."),
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Active"))
    notes = wagtail.fields.RichTextField(blank=True, default="", verbose_name=_("Notes"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    logo_image = models.ForeignKey(
        "wagtailimages.Image", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="+", verbose_name=_("Logo Image"),
        help_text=_("Optional logo displayed in the header."),
    )
    signature_image = models.ForeignKey(
        "wagtailimages.Image", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="+", verbose_name=_("Signature Image"),
        help_text=_("Optional signature image in the footer area."),
    )

    class Meta:
        abstract = True


class CertificationTemplate(AbstractCertificationTemplate):
    """Admin-editable certificate template."""

    class Meta:
        app_label = "shared"
        verbose_name = _("Certification Template")
        verbose_name_plural = _("Certification Templates")
        ordering = ["-is_active", "-updated_at"]

    def __str__(self):
        status = "✅" if self.is_active else "❌"
        return f"{status} {self.name}"

    def get_template_path(self):
        """Return the configured upload or the site's fallback certificate path."""
        if self.custom_template:
            return self.custom_template.path

        fallback = os.path.join(settings.BASE_DIR, "cert.html")
        if os.path.exists(fallback):
            return fallback
        return None

    def get_context(self, **kwargs) -> dict:
        """Template context for the certificate (defaults + caller overrides)."""
        context = {
            "recipient_name": kwargs.get("recipient_name", ""),
            "course_title": kwargs.get("course_title", ""),
            "organization_name": self.organization_name,
            "certificate_title": self.certificate_title,
            "footer_text": self.footer_text,
            "body_text": self.body_text,
            "certifies_text": self.certifies_text,
            "border_color": self.border_color,
            "accent_color": self.accent_color,
            "text_color": self.text_color,
        }
        context.update(kwargs)
        return context

    def render(self, **kwargs):
        """Render the configured certificate template or the built-in fallback."""
        context = self.get_context(**kwargs)
        template_path = self.get_template_path()

        if template_path and self.custom_template:
            with open(template_path, "r") as template_file:
                from django.template import Context, Template

                return Template(template_file.read()).render(Context(context))

        return render_to_string("certification/cert_fallback.html", context)
