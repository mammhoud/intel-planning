"""
Inertia/TSX views for the Custom Platforms product.

These views render Inertia TSX components instead of Django HTML templates,
serving interactive platform flows (dashboard, products, settings) through
the same URL patterns the Fusion HTML routes use for public pages.

Each view subclasses ``django_fusion.integrations.inertia.views.InertiaView``
and declares a ``component`` name that maps to a Vite-resolved TSX entry
point at ``frontend/src/components/pages/<Component>.tsx``.

Shared props (``appName``, ``authUser``, ``flashStatus``, ``csrfToken``,
``version``) are merged automatically by ``InertiaView.get()`` via
``HandleInertiaRequests.get_shared_props`` — view-specific props are added
in ``get_props()``.
"""

from __future__ import annotations

from django_fusion.integrations.inertia.views import InertiaView


class DashboardView(InertiaView):
    """Authenticated dashboard — real-time data, charts, interactions."""

    component = "Dashboard"
    require_auth = True

    def get_props(self, request):
        return {
            "welcomeMessage": f"Welcome back, {request.user.get_username() if request.user.is_authenticated else 'Guest'}!",
        }


class ProductsView(InertiaView):
    """Product catalog — CRUD, filtering, modals."""

    component = "Products"
    require_auth = True

    def get_props(self, request):
        return {}


class SettingsView(InertiaView):
    """User settings — forms, tabs, live validation."""

    component = "Settings"
    require_auth = True

    def get_props(self, request):
        return {
            "user": {
                "username": request.user.get_username() if request.user.is_authenticated else None,
                "email": request.user.email if request.user.is_authenticated else None,
            } if request.user.is_authenticated else None,
        }


class ReportsView(InertiaView):
    """Reports — date pickers, charts, exports."""

    component = "Reports"
    require_auth = True

    def get_props(self, request):
        return {}
