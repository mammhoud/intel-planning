"""BlogPost — reconstructed from admin/forms/api/services usage (no migrations).

Field set comes from ``apps/pages/blog/admin.py`` fieldsets/list_display;
helper methods (`get_reading_time`, `get_related_posts`) are re-implemented
from their call sites in ``api.py``.
"""

from __future__ import annotations

import math

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class BlogPost(models.Model):
    """A blog article with status workflow, categories, and tags."""

    STATUS_PUBLISHED = "published"
    STATUS_DRAFT = "draft"
    STATUS_ARCHIVED = "archived"
    STATUS_CHOICES = [
        (STATUS_PUBLISHED, _("Published")),
        (STATUS_DRAFT, _("Draft")),
        (STATUS_ARCHIVED, _("Archived")),
    ]

    title = models.CharField(max_length=300, verbose_name=_("Title"))
    slug = models.SlugField(max_length=320, unique=True, verbose_name=_("Slug"))
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blog_posts",
        verbose_name=_("Author"),
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT,
        db_index=True, verbose_name=_("Status"),
    )
    excerpt = models.TextField(blank=True, default="", verbose_name=_("Excerpt"))
    content = models.TextField(blank=True, default="", verbose_name=_("Content"))
    featured_image = models.ForeignKey(
        "wagtailimages.Image", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="+", verbose_name=_("Featured Image"),
    )
    categories = models.ManyToManyField(
        "blog.BlogCategory", blank=True, related_name="posts", verbose_name=_("Categories"),
    )
    tags = models.ManyToManyField(
        "blog.BlogTag", blank=True, related_name="posts", verbose_name=_("Tags"),
    )
    published_date = models.DateTimeField(null=True, blank=True, verbose_name=_("Published Date"))
    meta_description = models.CharField(
        max_length=255, blank=True, default="", verbose_name=_("Meta Description"),
    )
    # Present in the ``blog.BlogPost`` migration (NOT NULL, default 0) but lost
    # from the model source; declaring it keeps inserts from failing on the
    # column constraint.
    likes_count = models.IntegerField(
        default=0, verbose_name=_("Likes"),
        help_text=_("Number of likes this post has received"),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated"))

    class Meta:
        verbose_name = _("Blog Post")
        verbose_name_plural = _("Blog Posts")
        ordering = ["-published_date", "-created_at"]

    def __str__(self) -> str:
        return self.title

    def get_reading_time(self) -> int:
        """Estimated reading time in minutes (~200 words per minute)."""
        words = len((self.content or "").split())
        return max(1, math.ceil(words / 200))

    def get_related_posts(self, limit: int = 3):
        """Published posts sharing categories or tags, newest first."""
        qs = BlogPost.objects.filter(status=self.STATUS_PUBLISHED).exclude(pk=self.pk)
        related = qs.filter(categories__in=self.categories.all()) | qs.filter(
            tags__in=self.tags.all()
        )
        return related.order_by("-published_date").distinct()[:limit]
