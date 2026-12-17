"""``PortfolioItem`` — one project card in the portfolio grid."""

from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, PageChooserPanel
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet

from core.conditions import DisplayConditionMixin, visibility_field_panels

__all__ = ["PortfolioItem", "PortfolioItemViewSet"]


class PortfolioItem(DisplayConditionMixin, models.Model):
    """A published project — gated by the shared display conditions."""

    title = models.CharField(_("title"), max_length=200)
    slug = models.SlugField(_("slug"), unique=True, max_length=220)
    summary = models.CharField(_("summary"), max_length=300, blank=True, default="")
    image = models.ForeignKey(
        "wagtailimages.Image",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name=_("image"),
    )
    page = models.ForeignKey(
        "wagtailcore.Page",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        verbose_name=_("linked page"),
    )
    url = models.CharField(
        _("URL"), max_length=300, blank=True, default="",
        help_text=_("Used when no page is selected."),
    )
    is_published = models.BooleanField(_("published"), default=True, db_index=True)
    sort_order = models.IntegerField(_("sort order"), default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "portfolio"
        ordering = ["sort_order", "title"]
        verbose_name = _("portfolio item")
        verbose_name_plural = _("portfolio items")
        # ``portfolio.publish_portfolioitem`` is the codename
        # core.permissions.ACTION_PERMISSIONS maps ``portfolio.publish``
        # to — without declaring it here the role seed can never attach it.
        permissions = [
            ("publish_portfolioitem", "Can publish portfolio items"),
        ]

    def __str__(self) -> str:
        return self.title

    @property
    def href(self) -> str:
        if self.page_id:
            try:
                return self.page.url or ""
            except Exception:  # pragma: no cover - deleted page edge
                return ""
        return self.url


class PortfolioItemViewSet(SnippetViewSet):
    model = PortfolioItem
    menu_label = _("Portfolio")
    menu_icon = "image"
    list_display = ["title", "is_published", "sort_order"]
    list_filter = ["is_published"]
    search_fields = ["title", "summary"]
    panels = [
        FieldPanel("title"),
        FieldPanel("slug"),
        FieldPanel("summary"),
        FieldPanel("image"),
        MultiFieldPanel(
            [PageChooserPanel("page"), FieldPanel("url")],
            heading=_("Target"),
        ),
        MultiFieldPanel(
            [FieldPanel("is_published"), FieldPanel("sort_order")],
            heading=_("Display"),
        ),
        *visibility_field_panels(),
    ]


register_snippet(PortfolioItemViewSet)
