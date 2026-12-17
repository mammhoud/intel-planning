"""AppConfig for the blog plugin — label pinned to ``blog``."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class PluginsBlogConfig(AppConfig):
    """Editorial articles + moderation (label ``blog`` = every
    ``blog.<verb>_article`` permission codename used by
    ``core.permissions.ACTION_PERMISSIONS``)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "plugins.blog"
    label = "blog"
    verbose_name = _("Blog")
