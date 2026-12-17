"""AppConfig for the portfolio plugin — label pinned to ``portfolio``."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class PluginsPortfolioConfig(AppConfig):
    """Portfolio grid (label ``portfolio`` matches ACTION_PERMISSIONS
    codenames ``portfolio.view_portfolioitem`` …)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "plugins.portfolio"
    label = "portfolio"
    verbose_name = _("Portfolio")
