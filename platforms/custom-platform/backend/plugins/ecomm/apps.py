"""AppConfig for the ecomm plugin — label pinned to ``ecomm``."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class PluginsEcommConfig(AppConfig):
    """Cart/order tables (label ``ecomm`` matches the ACTION_PERMISSIONS
    codenames ``ecomm.change_cart`` / ``ecomm.view_order``)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "plugins.ecomm"
    label = "ecomm"
    verbose_name = _("Shop")

    def ready(self):
        # Register the login bridge so a guest cart follows the visitor into
        # their account instead of vanishing on the next request.
        from . import signals  # noqa: F401, PLC0415
