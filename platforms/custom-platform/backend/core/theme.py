"""Operit palette shared by Django admin (Unfold), Wagtail admin and docs.

The public Astro site defines the same values as CSS custom properties in
``frontend/src/styles/globals.css``.  Keep the two in sync: these constants are
the backend source of truth for Unfold's ``COLORS`` setting, and
``assets/static/css/admin_theme.css`` carries the literal values for Wagtail's
admin CSS variables.
"""

from __future__ import annotations

from typing import Any

__all__ = [
    "PALETTE",
    "TOKEN_MAP",
    "UNFOLD_SITE_LOGO",
    "unfold_colors",
]

#: Canonical Operit colours (light theme).  Dark theme overrides live in CSS.
PALETTE: dict[str, str] = {
    "paper": "#FCFCFA",
    "ink": "#1A1917",
    "muted": "#6F6D66",
    "line": "#E6E3DA",
    "card": "#FFFFFF",
    "link": "#0B57D0",
    "link_dark": "#0A49AF",
    "mark": "#FFE14D",
    "live": "#1E9E50",
    "brand_operit": "#3646A8",
}

#: Human-readable mapping between CSS custom properties and palette keys.
TOKEN_MAP: dict[str, str] = {
    "--op-paper": "paper",
    "--op-ink": "ink",
    "--op-muted": "muted",
    "--op-line": "line",
    "--op-card": "card",
    "--op-link": "link",
    "--op-link-dark": "link_dark",
    "--op-mark": "mark",
    "--op-live": "live",
    "--op-brand-operit": "brand_operit",
}

UNFOLD_SITE_LOGO = "/static/branding/operit/formints-logo-enhanced.svg"


def unfold_colors() -> dict[str, dict[str, Any]]:
    """Return the ``COLORS`` mapping Unfold expects for its Tailwind theme.

    Every weight is a hex string; Unfold converts hex values to comma-separated
    RGB triples at request time.  ``base`` is the paper/ink neutral ladder and
    ``primary`` is the hypermedia-blue accent ladder.
    """
    return {
        "base": {
            "50": PALETTE["paper"],
            "100": "#F7F6F3",
            "200": PALETTE["line"],
            "300": "#D6D2C8",
            "400": "#A8A49A",
            "500": PALETTE["muted"],
            "600": "#5A5852",
            "700": "#454440",
            "800": "#2E2D2A",
            "900": PALETTE["ink"],
            "950": "#131312",
        },
        "primary": {
            "50": "#EEF4FF",
            "100": "#DCE8FF",
            "200": "#C2D6FF",
            "300": "#97BBFF",
            "400": "#5A8FF5",
            "500": PALETTE["link"],
            "600": PALETTE["link_dark"],
            "700": "#083B8C",
            "800": "#072F70",
            "900": "#062454",
            "950": "#041838",
        },
        "font": {
            "subtle-light": "var(--color-base-500)",
            "subtle-dark": "var(--color-base-400)",
            "default-light": "var(--color-base-600)",
            "default-dark": "var(--color-base-300)",
            "important-light": "var(--color-base-900)",
            "important-dark": "var(--color-base-100)",
        },
    }