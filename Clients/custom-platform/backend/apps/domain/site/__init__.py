"""
Site views module.

Exports authentication views and non-auth views.

Canonical imports::
    from apps.domain.site.auth import LoginView
    from django_fusion.routes.views.notifications import NotificationView
    from django_fusion.core.health.views import health_check
"""

from django.shortcuts import redirect
from django.urls import reverse_lazy
from django_fusion.routes.views.notifications import NotificationView
from django_fusion.routes.views.tags import EnhancedTagsView as TagsView

# Auth views
from apps.domain.site.auth import *  # noqa: F401, F403

# Non-auth views
from apps.domain.site.views import (  # noqa: F401
    PaymentsView,
    SearchView,
)


def profile_page(request):
    """Legacy entry point — the profile now lives at ``/profile/``.

    ``handlers`` is not a mounted URL namespace (only the django-fusion
    ``pages`` application is), so this used to raise ``NoReverseMatch``. The
    canonical name is ``pages:profile``.
    """
    return redirect(reverse_lazy("pages:profile"))
