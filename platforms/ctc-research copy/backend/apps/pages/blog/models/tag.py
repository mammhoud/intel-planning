"""BlogTag — reconstructed from admin/forms/services usage (no migrations)."""

from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _


class BlogTag(models.Model):
    """Tag used to label blog posts."""

    name = models.CharField(max_length=100, unique=True, verbose_name=_("Tag Name"))
    slug = models.SlugField(max_length=120, unique=True, verbose_name=_("Slug"))

    class Meta:
        verbose_name = _("Blog Tag")
        verbose_name_plural = _("Blog Tags")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def get_post_count(self) -> int:
        """Number of published posts carrying this tag."""
        return self.posts.filter(status="published").count()
