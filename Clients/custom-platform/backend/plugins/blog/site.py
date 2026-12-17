"""Blog plugin routing — django-fusion ``Application`` + ``ModelViewset``.

Imports the full django-fusion routing vocabulary:

* :class:`~django_fusion.routes.core.sites.Application` — the public +
  editorial routes (``menu_path`` entries carry menu metadata).
* :class:`~django_fusion.routes.models.crud.ModelViewset` — the Article CRUD
  surface (moderation tool) exposed as a nested viewset.
* :class:`~django_fusion.routes.core.sites.Module` — the per-plugin wrapper;
  ``core.catalogue.build_module`` aggregates all four plugins'
  Applications under ``/components/``.

Routes (mounted under ``/components/blog/`` by the aggregate)::

    /components/blog/                     article list (+ submit form)
    /components/blog/submit/              POST — forces status=pending
    /components/blog/mine/                the author's own articles
    /components/blog/moderation/          moderator queue
    /components/blog/moderation/<pk>/     POST approve / reject
    /components/blog/<slug>/              public detail (+ owner preview)
"""

from __future__ import annotations

from django.urls import path
from django.utils.translation import gettext_lazy as _
from django_fusion.routes.core.base import menu_path
from django_fusion.routes.core.sites import Application, Module
from django_fusion.routes.models.crud import ModelViewset

from . import views
from .models import Article
from .permissions import can_moderate, can_publish

__all__ = [
    "Application",
    "ArticleViewset",
    "Module",
    "blog_application",
    "blog_module",
]


class ArticleViewset(ModelViewset):
    """Article CRUD — the moderator's tool (queue lives at /moderation/)."""

    icon = "article"
    model = Article

    list_columns = ("title", "author", "status", "submitted_at", "published_at")
    list_filter_fields = ("status",)
    list_search_fields = ("title", "summary")

    def has_view_permission(self, user, obj=None):
        if obj is not None:
            # Owners can always see their own submission.
            author_id = getattr(getattr(obj, "author", None), "pk", None)
            if author_id is not None and getattr(user, "pk", None) == author_id:
                return True
            return can_moderate(user) or obj.status == Article.PUBLISHED
        # The CRUD index lists every status — moderator tool only (the public
        # read surface is views.article_list / article_detail).
        return can_moderate(user)

    def has_add_permission(self, user):
        return bool(getattr(user, "is_authenticated", False))

    def has_change_permission(self, user, obj=None):
        # Editing a *published/pending* article is a moderation act.
        if obj is not None and obj.status in (Article.PUBLISHED, Article.PENDING):
            return can_publish(user)
        author_id = getattr(getattr(obj, "author", None), "pk", None) if obj else None
        return getattr(user, "pk", None) == author_id or can_publish(user)

    def has_delete_permission(self, user, obj=None):
        return can_publish(user)


class BlogApplication(Application):
    """Public blog + editorial workflow routes."""

    title = "Blog"
    icon = "article"
    app_name = "blog"
    viewsets = [ArticleViewset()]

    urlpatterns = [
        menu_path("", views.article_list, name="articles", icon="article", title="Articles"),
        menu_path("submit/", views.submit_article, name="submit", icon="edit", title="Submit article"),
        menu_path("mine/", views.my_articles, name="mine", icon="person", title="My articles"),
        menu_path(
            "moderation/",
            views.moderation_queue,
            name="moderation_queue",
            icon="rule",
            title="Moderation queue",
        ),
        path("moderation/<int:pk>/", views.moderate_article, name="moderate"),
        # NOTE: the detail route is deliberately `articles/<slug>/` — a bare
        # `<slug:slug>/` would swallow the ArticleViewset's `article/` prefix
        # (a Viewset's own urlpatterns resolve BEFORE its child viewsets).
        path("articles/<slug:slug>/", views.article_detail, name="detail"),
    ]


#: The Application the catalogue mounts (site_module/application_attr).
blog_application = BlogApplication()

blog_module = Module(title=_("Blog"), icon="article", viewsets=[blog_application])
