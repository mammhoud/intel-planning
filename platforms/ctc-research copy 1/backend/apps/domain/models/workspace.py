import uuid

from django.conf import settings
from django.contrib.sites.models import Site
from django.core.validators import MaxLengthValidator, URLValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.domain.contrib.models import Corporate


class AbstractWorkspace(models.Model):
    """Workspace schema reconstructed from migrations/0001_initial.py.

    The original base class lived in ``django_fusion.models.workspace``,
    which is absent from the installed django-fusion in this checkout.
    """

    id = models.UUIDField(
        default=uuid.uuid4, editable=False, primary_key=True, serialize=False,
        help_text=_("Unique identifier"),
    )
    created_at = models.DateTimeField(
        auto_now_add=True, db_index=True, help_text=_("Creation timestamp")
    )
    updated_at = models.DateTimeField(auto_now=True, help_text=_("Last update timestamp"))
    name = models.CharField(
        max_length=100, verbose_name=_("Workspace Name"),
        help_text=_("The name of your workspace"),
    )
    description = models.TextField(
        blank=True, null=True, verbose_name=_("Description"),
        help_text=_("Brief description of the workspace (500 chars max)"),
        validators=[MaxLengthValidator(500)],
    )
    module = models.CharField(
        max_length=20, default="dev", verbose_name=_("Module Type"),
        choices=[
            ("dev", _("Development")),
            ("test", _("Testing")),
            ("design", _("Design")),
            ("data", _("Data Science")),
            ("marketing", _("Marketing")),
            ("sales", _("Sales")),
            ("ops", _("Operations")),
        ],
    )
    is_active = models.BooleanField(
        default=True, verbose_name=_("Active"),
        help_text=_("Is this workspace currently active?"),
    )
    template_name = models.CharField(
        max_length=255, default="Default", verbose_name=_("Template Name")
    )
    template_suffix = models.CharField(
        max_length=255, default="Template", verbose_name=_("Template Suffix")
    )
    template_version = models.CharField(
        max_length=20, default="1.0.0", verbose_name=_("Version"),
        help_text=_("Semantic version (e.g., 2.1.5)"),
    )
    template_license = models.CharField(
        max_length=20, default="mit", verbose_name=_("License Type"),
        choices=[
            ("mit", _("MIT License")),
            ("apache", _("Apache License 2.0")),
            ("gpl", _("GNU GPL v3")),
            ("proprietary", _("Proprietary")),
            ("custom", _("Custom License")),
        ],
    )
    template_free = models.BooleanField(default=False, verbose_name=_("Free Template"))
    template_description = models.TextField(blank=True, default="", verbose_name=_("Template Description"))
    template_keywords = models.CharField(
        max_length=255, default="template,dashboard,admin", verbose_name=_("Keywords"),
        help_text=_("Comma-separated keywords for search"),
    )
    creator_name = models.CharField(
        max_length=255, blank=True, default="", verbose_name=_("Creator Name")
    )
    creator_url = models.URLField(
        blank=True, default="", verbose_name=_("Creator URL"), validators=[URLValidator()]
    )
    social_links = models.JSONField(
        blank=True, default=dict, verbose_name=_("Social Links"),
        help_text=_("Key-value pairs of social media links"),
    )
    documentation_links = models.JSONField(
        blank=True, default=dict, verbose_name=_("Documentation Links"),
        help_text=_("Key-value pairs of documentation resources"),
    )
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
        related_name="created_workspaces", verbose_name=_("Creator"),
    )

    class Meta:
        abstract = True


class Workspace(AbstractWorkspace):
    """Concrete LMS workspace with site and company relationships."""

    sites = models.ManyToManyField(
        Site,
        related_name="workspaces",
        verbose_name=_("Associated Sites"),
        help_text=_("Sites this workspace is available on"),
    )
    company = models.ForeignKey(
        Corporate,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="workspaces",
        verbose_name=_("Company"),
    )
    def __str__(self):
        return f"{self.name} ({self.get_module_display()})"

    class Meta:
        app_label = "shared"
        db_table = "workspaces"
        verbose_name = _("Workspace")
        verbose_name_plural = _("Workspaces")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["module"]),
            models.Index(fields=["template_name"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "company"], name="unique_workspace_name_per_company"
            )
        ]
