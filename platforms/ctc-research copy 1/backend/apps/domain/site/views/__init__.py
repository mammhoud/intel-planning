"""Domain non-auth site views — reconstructed exports.

``apps.domain.site`` imports ``PaymentsView`` and ``SearchView`` from this
package; the original implementations are missing from this checkout. The
legacy ``payments.py`` / ``search.py`` modules in the parent package reference
removed code paths (``core.CI``/``core.commons``) and are intentionally not
imported here.
"""

from __future__ import annotations

from django.views.generic import TemplateView

__all__ = ["PaymentsView", "SearchView"]


class PaymentsView(TemplateView):
    """Payments history/overview page (reconstructed shell)."""

    template_name = "payments/payments.html"


class SearchView(TemplateView):
    """Site search page (reconstructed shell)."""

    template_name = "search/search.html"
