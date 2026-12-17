"""``Article`` — the moderated editorial unit.

Status workflow::

    draft ──submit──▶ pending ──approve──▶ published
                        │                    ▲
                        └──reject──▶ rejected ┘ (resubmit)

* ``submit_article`` forces ``pending`` server-side — a crafted POST can
  never self-publish (the ``structa-landing.md`` moderation guarantee).
* Custom permissions ``blog.publish_article`` / ``blog.moderate_article``
  are declared here so ``core.permissions.ACTION_PERMISSIONS``
  codenames resolve after the initial migration.
"""

from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from wagtail.fields import RichTextField

__all__ = ["Article"]


class Article(models.Model):
    """One submitted/published article."""

    DRAFT = "draft"
    PENDING = "pending"
    PUBLISHED = "published"
    REJECTED = "rejected"
    STATUS_CHOICES = [
        (DRAFT, _("Draft")),
        (PENDING, _("Pending review")),
        (PUBLISHED, _("Published")),
        (REJECTED, _("Rejected")),
    ]

    title = models.CharField(_("title"), max_length=200)
    slug = models.SlugField(_("slug"), unique=True, max_length=220)
    summary = models.CharField(_("summary"), max_length=300, blank=True, default="")
    body = RichTextField(_("body"), blank=True, default="")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="articles",
        verbose_name=_("author"),
    )
    status = models.CharField(
        _("status"),
        max_length=20,
        choices=STATUS_CHOICES,
        default=DRAFT,
        db_index=True,
    )
    submitted_at = models.DateTimeField(_("submitted at"), null=True, blank=True)
    reviewed_at = models.DateTimeField(_("reviewed at"), null=True, blank=True)
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_articles",
        verbose_name=_("reviewer"),
    )
    rejection_reason = models.TextField(_("rejection reason"), blank=True, default="")
    published_at = models.DateTimeField(_("published at"), null=True, blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        app_label = "blog"
        ordering = ["-published_at", "-created_at"]
        verbose_name = _("article")
        verbose_name_plural = _("articles")
        permissions = [
            ("publish_article", "Can publish articles"),
            ("moderate_article", "Can moderate (approve/reject) articles"),
        ]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        return f"/components/blog/articles/{self.slug}/"

    # ── workflow helpers (server-side enforced) ─────────────────────────
    @classmethod
    def public(cls):
        """Published articles, newest first."""
        return cls.objects.filter(status=cls.PUBLISHED)

    def submit(self) -> None:
        """Mark pending — the ONLY path a non-moderator can move through."""
        self.status = self.PENDING
        self.submitted_at = timezone.now()
        self.save(update_fields=["status", "submitted_at", "updated_at"])

    def approve(self, reviewer) -> None:
        self.status = self.PUBLISHED
        self.reviewer = reviewer
        self.reviewed_at = timezone.now()
        self.published_at = self.published_at or timezone.now()
        self.rejection_reason = ""
        self.save(
            update_fields=[
                "status",
                "reviewer",
                "reviewed_at",
                "published_at",
                "rejection_reason",
                "updated_at",
            ]
        )

    def reject(self, reviewer, reason: str = "") -> None:
        self.status = self.REJECTED
        self.reviewer = reviewer
        self.reviewed_at = timezone.now()
        self.rejection_reason = reason
        self.save(
            update_fields=[
                "status",
                "reviewer",
                "reviewed_at",
                "rejection_reason",
                "updated_at",
            ]
        )
