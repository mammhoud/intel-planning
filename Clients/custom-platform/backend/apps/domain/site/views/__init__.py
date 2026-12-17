"""
Non-authentication views for domain.

Canonical imports::
    from apps.domain.site.views import NotificationView
    from apps.domain.site.views import PaymentsView
    from apps.domain.site.views import SearchView
    from apps.domain.site.views import TagsView
    from django_fusion.core.health.views import HealthCheckView
"""

from django_fusion.routes.views.notifications import NotificationView
from django_fusion.routes.views.tags import EnhancedTagsView as TagsView

from .payments import PaymentsView  # noqa: F401
from .profile import PROFILE_TABS, ProfileTabView  # noqa: F401
from .search import SearchView  # noqa: F401

__all__ = [
    "PROFILE_TABS",
    "NotificationView",
    "PaymentsView",
    "ProfileTabView",
    "SearchView",
    "TagsView",
]
