"""Persisted runtime toggles for the product plugin catalogue."""

from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _


class PluginState(models.Model):
    """Whether a declared plugin is mounted on the next process load.

    Missing rows mean "enabled" so a fresh database keeps the full catalogue
    without requiring a seed step. The catalogue is code-declared in
    :mod:`core.catalogue`; this model only stores operator overrides.
    """

    plugin_name = models.CharField(_("plugin"), max_length=64, unique=True)
    enabled = models.BooleanField(_("enabled"), default=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        ordering = ["plugin_name"]
        verbose_name = _("plugin state")
        verbose_name_plural = _("plugin states")

    def __str__(self) -> str:
        return f"{self.plugin_name}: {'enabled' if self.enabled else 'disabled'}"