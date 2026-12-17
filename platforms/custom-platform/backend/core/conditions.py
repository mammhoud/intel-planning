"""Component display conditions — one evaluator, one checker.

Editors set *visibility* on a nav link, a StreamField block or a plugin object
(required roles, required permissions, anonymous gate, publish window).  All of
those funnel through :func:`can_display`, which delegates to
:func:`core.permissions.can` — which in turn wraps the repository's
existing ``django_fusion.comp.tags.user_role`` helpers.  There is deliberately
no second permission implementation anywhere.

Usage in templates::

    {% load fusion_conditions %}
    {% if block|may_display:request.user %}…{% endif %}
    {% display_condition obj request.user as ok %}
"""

from __future__ import annotations

from typing import Any

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .permissions import has_any_role

__all__ = [
    "DisplayConditionMixin",
    "can_display",
    "visibility_field_panels",
]


def _as_list(value: Any) -> list[str]:
    """Normalise a JSONField / list / comma string into a list of strings."""
    if not value:
        return []
    if isinstance(value, str):
        return [part.strip() for part in value.split(",") if part.strip()]
    if isinstance(value, (list, tuple, set)):
        return [str(item) for item in value if str(item).strip()]
    return []


class DisplayConditionMixin(models.Model):
    """Reusable visibility fields for anything an editor can gate.

    Declared abstract so both plugin models and ``apps.content`` snippets can
    inherit the identical columns and the identical evaluator.
    """

    required_roles = models.JSONField(
        _("required roles"),
        default=list,
        blank=True,
        help_text=_(
            "Show only when the visitor holds at least one of these roles "
            "(Author, Editor, Moderator)."
        ),
    )
    required_permissions = models.JSONField(
        _("required permissions"),
        default=list,
        blank=True,
        help_text=_(
            "Show only when the visitor holds every one of these permissions "
            "(e.g. blog.moderate_article)."
        ),
    )
    hide_when_anonymous = models.BooleanField(
        _("hide from anonymous visitors"),
        default=False,
        help_text=_("When enabled, signed-out visitors never see this."),
    )
    visible_from = models.DateTimeField(
        _("visible from"),
        null=True,
        blank=True,
        help_text=_("Optional schedule start. Empty means immediately."),
    )
    visible_until = models.DateTimeField(
        _("visible until"),
        null=True,
        blank=True,
        help_text=_("Optional schedule end. Empty means indefinitely."),
    )

    class Meta:
        abstract = True


def visibility_field_panels() -> list[Any]:
    """Return the shared Wagtail panels for the visibility fields.

    Imported lazily so model modules stay importable in non-Wagtail contexts
    (CI template/registry tasks) without pulling the admin panel stack in.
    """
    from wagtail.admin.panels import FieldPanel, MultiFieldPanel

    return [
        MultiFieldPanel(
            [
                FieldPanel("hide_when_anonymous"),
                FieldPanel("required_roles"),
                FieldPanel("required_permissions"),
                FieldPanel("visible_from"),
                FieldPanel("visible_until"),
            ],
            heading=_("Visibility"),
        )
    ]


def can_display(instance: Any, user: Any = None, *, now: Any = None) -> bool:
    """Return True when *instance*'s display conditions are satisfied.

    Safe by construction: any attribute the instance does not declare is
    treated as unconditioned, so the helper can wrap plain block values as well
    as models.
    """
    if instance is None:
        return False

    now = now or timezone.now()

    if getattr(instance, "hide_when_anonymous", False) and not getattr(
        user, "is_authenticated", False
    ):
        return False

    visible_from = getattr(instance, "visible_from", None)
    if visible_from and now < visible_from:
        return False

    visible_until = getattr(instance, "visible_until", None)
    if visible_until and now > visible_until:
        return False

    required_roles = _as_list(getattr(instance, "required_roles", None))
    if required_roles and not has_any_role(user, required_roles):
        return False

    required_permissions = _as_list(getattr(instance, "required_permissions", None))
    if required_permissions:
        if not getattr(user, "is_authenticated", False):
            return False
        for codename in required_permissions:
            try:
                if not user.has_perm(codename):
                    return False
            except Exception:
                return False

    return True
