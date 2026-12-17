"""Icon keys used by the content stream blocks.

``FeatureBlock``/``ServiceBlock`` store either raw SVG path data (``d="..."``)
or a short icon key seeded by ``seed_pages``. Templates must never print a key
into the ``d`` attribute — the browser rejects it with
``<path> attribute d: Expected moveto path command``. Resolve through
:func:`resolve_icon_path` instead.
"""

from __future__ import annotations

# Outline (24x24, stroke) paths keyed by the names used in seeded content.
ICON_PATHS: dict[str, str] = {
    # Programme / agenda document.
    "programme": (
        "M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293"
        "l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
    ),
    # A room full of people.
    "room": (
        "M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857"
        "M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0"
        "M15 7a3 3 0 11-6 0 3 3 0 016 0z"
    ),
    # Recording.
    "record": (
        "M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14"
        "M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"
    ),
    # Session format / agenda lines.
    "format": "M4 6h16M4 12h10M4 18h14",
    # Registration / audience.
    "register": (
        "M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0z"
        "M3 20a6 6 0 0112 0v1H3v-1z"
    ),
    # Judging scales.
    "judging": (
        "M3 6l3 1m0 0l-3 9a5 5 0 006 0M6 7l3 9M6 7h12m0 0l-3 9a5 5 0 006 0"
        "m0-9l-3-1m3 1l-3 9M12 4v16"
    ),
    # Shortlist checklist.
    "shortlist": (
        "M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2"
        "M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"
        "m-6 9l2 2 4-4"
    ),
    # Trophy / awards.
    "awards": "M8 21h8m-4-4v4m-4-4a4 4 0 01-4-4V5h12v8a4 4 0 01-4 4H8zM4 5h4M16 5h4",
    # Bilingual / globe.
    "bilingual": (
        "M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945"
        "M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064"
        "M15 20.488V18a2 2 0 012-2h3.064"
    ),
}

DEFAULT_ICON_PATH = "M13 10V3L4 14h7v7l9-11h-7z"


def resolve_icon_path(value: str | None) -> str:
    """Return SVG path data for an icon key, or the value when it already is one."""
    value = (value or "").strip()
    if not value:
        return ""
    # Raw path data always starts with a moveto command.
    if value[0] in ("M", "m"):
        return value
    return ICON_PATHS.get(value.lower(), DEFAULT_ICON_PATH)
