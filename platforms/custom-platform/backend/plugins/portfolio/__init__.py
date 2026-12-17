"""Portfolio plugin — project grid, filters and detail links.

``PortfolioItem`` is a snippet (Wagtail admin → Snippets) and carries the
shared display conditions, so a portfolio card can be gated by role,
permission, anonymity or a publish window through the same
``can_display`` checker as nav links and components.
"""
