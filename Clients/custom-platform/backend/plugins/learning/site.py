"""Learning plugin routing — the canonical django-fusion Application owner.

``core.catalogue`` resolves this module
(``site_module="plugins.learning.site"``, ``application_attr=
"learning_application"``) when it mounts the aggregated ``/components/``
module, and the root URL conf mounts the SAME singleton at ``/learning/`` —
one instance, one namespace (``learning``), so every existing
``reverse("learning:…")`` keeps resolving.

The django-fusion routing contract (``Module`` → ``Application`` → viewset)
is imported here so the plugin's routing vocabulary lives in one place.
"""

from __future__ import annotations

from django_fusion.routes.core.sites import Application, Module

from .fusion import LearningApplication

#: The one Application instance — mounted at /learning/ (root URL conf) and
#: aggregated under /components/ (core.catalogue.build_module).
learning_application = LearningApplication()

#: Per-plugin Module wrapper (Application inside a Module is the django-fusion
#: routing shape; the cross-plugin aggregate is built by build_module()).
learning_module = Module(
    title="Learning",
    icon="school",
    viewsets=[learning_application],
)

__all__ = ["Application", "Module", "learning_application", "learning_module"]
