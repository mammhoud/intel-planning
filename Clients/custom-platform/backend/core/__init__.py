"""Shared core infrastructure for Custom Platforms.

``core`` is the one installed Django app behind every product plugin
(:mod:`plugins.blog`, :mod:`plugins.ecomm`, :mod:`plugins.portfolio`,
:mod:`plugins.learning`) and the landing navigation module. It owns the
cross-cutting concerns so no plugin grows its own copy:

* :mod:`core.permissions` — the single permission checker.
* :mod:`core.conditions` — display conditions + ``DisplayConditionMixin``.
* :mod:`core.templatetags.fusion_conditions` — the template surface.
* :mod:`core.registry` — capability declarations for the fusion registry.
* :mod:`core.catalogue` — the ordered plugin list and the ``Module``
  aggregator mounted at ``/components/``.
* :mod:`core.management.commands.add_plugin` — scaffolding CLI.
* :mod:`core.site` — the landing navigation module (``LandingModule``,
  ``get_nav_items``).
"""

__all__: list[str] = []
