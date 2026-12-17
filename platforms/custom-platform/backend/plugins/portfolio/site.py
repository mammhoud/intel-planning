"""Portfolio plugin routing — django-fusion ``Application`` + ``ModelViewset``.

Routes (mounted under ``/components/portfolio/``)::

    /components/portfolio/          public grid (display-condition filtered)
    /components/portfolio/item/…    PortfolioViewset (editor CRUD)
"""

from __future__ import annotations

from django.utils.translation import gettext_lazy as _
from django_fusion.routes.core.base import menu_path
from django_fusion.routes.core.sites import Application, Module
from django_fusion.routes.models.crud import ModelViewset

from core.permissions import can

from . import views
from .models import PortfolioItem

__all__ = [
    "Application",
    "Module",
    "PortfolioViewset",
    "portfolio_application",
    "portfolio_module",
]


class PortfolioViewset(ModelViewset):
    """Editor CRUD for portfolio items."""

    icon = "image"
    model = PortfolioItem

    list_columns = ("title", "is_published", "sort_order")
    list_filter_fields = ("is_published",)
    list_search_fields = ("title", "summary")

    def has_view_permission(self, user, obj=None):
        return can(user, "portfolio.view") or can(user, "portfolio.add")

    def has_add_permission(self, user):
        return can(user, "portfolio.add")

    def has_change_permission(self, user, obj=None):
        return can(user, "portfolio.change")

    def has_delete_permission(self, user, obj=None):
        return can(user, "portfolio.change")


class PortfolioApplication(Application):
    """Public grid + editor surface."""

    title = "Portfolio"
    icon = "image"
    app_name = "portfolio"
    viewsets = [PortfolioViewset()]

    urlpatterns = [
        menu_path("", views.portfolio_list, name="list", icon="image", title="Portfolio"),
    ]


portfolio_application = PortfolioApplication()

portfolio_module = Module(
    title=_("Portfolio"), icon="image", viewsets=[portfolio_application]
)
