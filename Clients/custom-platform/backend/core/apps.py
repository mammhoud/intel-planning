"""AppConfig for the shared plugin infrastructure app."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class CoreConfig(AppConfig):
    """Cross-plugin permission, condition, registry and CLI infrastructure."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    label = "core"
    verbose_name = _("Core infrastructure")

    def ready(self) -> None:
        """Publish product-plugin capabilities to the fusion plugin registry.

        ``django_fusion.plugins.manager.pm`` only knows the framework's own
        plugins unless a module is registered with it, so the product plugins
        register their ``register_plugin_specs`` hookimpl here.  Registration is
        best-effort: an older django-fusion without the hookspec must not break
        startup.
        """
        try:
            from django_fusion.plugins.manager import pm

            from . import registry

            if pm.get_plugin("core.registry") is None:
                pm.register(registry, "core.registry")
        except Exception:  # pragma: no cover - defensive; registry is optional
            import logging

            logging.getLogger(__name__).debug(
                "Could not register plugin specs with the fusion plugin manager",
                exc_info=True,
            )
