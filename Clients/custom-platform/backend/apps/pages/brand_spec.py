"""
Brand-kit strategy data — the *why* behind each product's mark.

The single source of truth for every render road (served over
``GET /apis/brand/``): the Astro /brand/ page, the product-tooltip brand
modal, and the Django brand boards all render these stories. The logo SVG
glyphs themselves live in content/blocks/product_logo.html and
frontend/src/components/ui/ProductLogo.astro.

Each entry carries the brandkit-style story for one product:
- ``essence``  — the one-line brand promise (large type on the board).
- ``metaphor`` — the symbolic idea the mark is built from.
- ``construction`` — the geometry/negative-space logic of the mark.
- ``voice`` — the typographic character (display vs mono emphasis).
- ``palette`` — the shared system swatches the brand sits in (accent first).
"""

BRAND_SPEC = {
    # Four dummy brands for the seeded demo catalogue — one per catalogue
    # product, each with its own constructed mark. They are demo identities:
    # no product here is a real third-party brand. `brand` selects the hue
    # token in globals.css (--op-brand-<brand>), `mark` selects the glyph in
    # content/blocks/product_logo.html + ProductLogo.astro.
    "signalroom": {
        "brand": "signalroom",
        "mark": "spark",
        "name": "Signalroom",
        "role": "Live audience tool · Room · Hall · Festival",
        "essence": "The room, answered.",
        "metaphor": "A signal caught inside a bracket — the audience's question, turned into a result everyone sees.",
        "construction": "A four-point spark between two uprights: input (the room) held, output (the screen) aimed back at it.",
        "voice": "Bricolage display for the product name · JetBrains Mono for the poll tally.",
        "palette": ["signalroom", "paper", "ink", "line", "mark"],
    },
    "runbook": {
        "brand": "runbook",
        "mark": "ascent",
        "name": "Runbook",
        "role": "Programme workspace · Solo · Studio · Agency",
        "essence": "The running order, held.",
        "metaphor": "A rising path of steps — the day, sequenced, with a verified tick where it goes live.",
        "construction": "Three ascending steps on a ruled baseline, the check sitting at the summit of the final step.",
        "voice": "Bricolage display for the product name · JetBrains Mono for cue times.",
        "palette": ["runbook", "paper", "ink", "line", "link"],
    },
    "seatmap": {
        "brand": "seatmap",
        "mark": "isometric",
        "name": "Seatmap",
        "role": "Floorplans & check-in · Table · Ballroom · Venue",
        "essence": "Every guest, placed.",
        "metaphor": "A floorplan seen in perspective — the room as a plan you can walk, table by table.",
        "construction": "Three planes in axonometric projection: the floor, the tables, and the walk line that ties them.",
        "voice": "Bricolage display for the product name · JetBrains Mono for table counts.",
        "palette": ["seatmap", "paper", "ink", "line", "live"],
    },
    "debrief": {
        "brand": "debrief",
        "mark": "research",
        "name": "Debrief",
        "role": "Post-event reporting · Free · Season · Programme",
        "essence": "What the room said, on the record.",
        "metaphor": "A focused centre with intersecting paths — every answer traced back to the evidence that produced it.",
        "construction": "A ring with a solid centre and cross-axis paths: the findings held, the routes to them visible.",
        "voice": "Bricolage display for the product name · JetBrains Mono for scores.",
        "palette": ["debrief", "paper", "ink", "line", "link"],
    },
}


# System swatch tokens → CSS variables (resolved at build so templates stay
# dumb and both render roads match exactly).
_SYSTEM_SWATCH_VARS = {
    "paper": "var(--op-paper)",
    "ink": "var(--op-ink)",
    "line": "var(--op-line)",
    "link": "var(--op-link)",
    "live": "var(--op-live)",
    "mark": "var(--op-mark)",
}


def swatch_style(token: str) -> str:
    """Inline ``background:`` style for one palette swatch token.

    Brand tokens (signalroom/runbook/seatmap/debrief/operit) use their own
    hue (``--op-brand-<token>``); system tokens (paper/ink/line/…) map to the
    shared op-* variables. The resolved ``style`` ships on every board
    swatch so no render road resolves tokens itself.
    """
    system = _SYSTEM_SWATCH_VARS.get(token)
    return f"background:hsl({system})" if system else f"background:hsl(var(--brand-{token}))"


def _swatches_from_tokens(tokens) -> list[dict]:
    """Resolve palette tokens to ``{token, style}`` swatch dicts."""
    return [{"token": token, "style": swatch_style(token)} for token in tokens]


def _swatches_from_hex(hexes: list[str]) -> list[dict]:
    """Resolve hex colours to ``{token, style}`` swatch dicts (editor override)."""
    return [{"token": hex_value, "style": f"background:{hex_value}"} for hex_value in hexes]


def get_brand_boards(products_page=None, brand_page=None) -> list[dict]:
    """The brand kit boards — one per live, non-hidden product card.

    Single source of truth for the /brand/ page, the Astro brand.astro road
    and the product-tooltip brand modal: each board joins the product card
    (title/href/logo) with its BRAND_SPEC story and pre-resolved swatches.

    ``brand_page`` (a BrandPage) carries editor-authored palette overrides
    (BrandPage.palette_overrides → get_palette_overrides); when a product has
    an override its board swatches replace the hardcoded BRAND_SPEC palette.
    """
    from apps.pages.models import BrandPage, ProductsPage

    page = products_page or ProductsPage.objects.first()
    if page is None:
        return []
    if brand_page is None:
        brand_page = BrandPage.objects.first()
    overrides = brand_page.get_palette_overrides() if brand_page is not None else {}
    cards = page.get_product_cards()
    boards = []
    for card in cards:
        spec = BRAND_SPEC.get(card["slug"], {})
        if not spec:
            continue
        override = overrides.get(card["slug"])
        boards.append(
            {
                **card,
                **spec,
                "mark": spec.get("mark", card["logo_style"]),
                "swatches": (
                    _swatches_from_hex(override)
                    if override
                    else _swatches_from_tokens(spec.get("palette", []))
                ),
                # href comes from the product card (get_product_cards sets it).
            }
        )
    return boards

