"""BlogComment — reconstructed from admin/api usage (no migrations)."""

from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class BlogComment(models.Model):
    """Reader comment on a blog post (moderated via ``is_approved``)."""

    post = models.ForeignKey(
        "blog.BlogPost", on_delete=models.CASCADE, related_name="comments",
        verbose_name=_("Post"),
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blog_comments",
        verbose_name=_("Author"),
    )
    content = models.TextField(verbose_name=_("Comment"))
    is_approved = models.BooleanField(default=False, verbose_name=_("Approved"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created"))

    class Meta:
        verbose_name = _("Blog Comment")
        verbose_name_plural = _("Blog Comments")
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Comment by {self.author} on {self.post}"
