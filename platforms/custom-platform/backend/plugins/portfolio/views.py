"""Portfolio views — the public grid."""

from __future__ import annotations

from django.shortcuts import render

from core.conditions import can_display

from .models import PortfolioItem

__all__ = ["portfolio_list"]


def portfolio_list(request):
    """Published items that also pass their display conditions."""
    items = [
        item
        for item in PortfolioItem.objects.filter(is_published=True).select_related(
            "image", "page"
        )
        if can_display(item, request.user)
    ]
    return render(request, "portfolio/list.html", {"items": items})
