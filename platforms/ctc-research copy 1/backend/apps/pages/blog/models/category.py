"""BlogCategory — reconstructed from admin/forms/services usage (no migrations)."""

from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _


class BlogCategory(models.Model):
    """Category grouping blog posts."""

    name = models.CharField(max_length=100, unique=True, verbose_name=_("Category Name"))
    slug = models.SlugField(max_length=120, unique=True, verbose_name=_("Slug"))
    description = models.TextField(blank=True, default="", verbose_name=_("Description"))

    class Meta:
        verbose_name = _("Blog Category")
        verbose_name_plural = _("Blog Categories")
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def get_post_count(self) -> int:
        """Number of published posts in this category."""
        return self.posts.filter(status="published").count()
