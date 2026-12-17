"""Dynamic CMS pages — best-effort reconstruction (no migrations survive).

The ``Dynamic*`` page classes referenced by ``apps.content.wagtail_hooks``
came from the merged ``www.content`` app; neither their source nor any
migration or dump row survives in this checkout. These minimal ``Page``
subclasses restore the import/registration surface. They intentionally add
no extra fields, so a later ``makemigrations`` will propose their (empty)
child tables; restore the originals from the original repository when
possible.

``page_to_dict`` is a generic helper that serialises a page's stream fields
to plain dicts for the Astro render road (the original implementation is
missing; this version covers the common ``body``/``head`` StreamField case).
"""

from __future__ import annotations

from wagtail.models import Page


class DynamicPageMixin:
    """Marker mixin for the dynamic CMS page family."""


class DynamicHomePage(DynamicPageMixin, Page):
    """Generic home page variant rendered from dynamic CMS content."""


class DynamicAboutPage(DynamicPageMixin, Page):
    """Generic about page variant rendered from dynamic CMS content."""


class DynamicFaqPage(DynamicPageMixin, Page):
    """Generic FAQ page variant rendered from dynamic CMS content."""


class DynamicPrivacyPage(DynamicPageMixin, Page):
    """Generic privacy page variant rendered from dynamic CMS content."""


class DynamicContactPage(DynamicPageMixin, Page):
    """Generic contact page variant rendered from dynamic CMS content."""


class DynamicDashboardPage(DynamicPageMixin, Page):
    """Generic dashboard page variant rendered from dynamic CMS content."""


def _block_to_dict(block) -> dict:
    """Serialise a single StreamField block (raw or bound) to a dict."""
    if hasattr(block, "raw_data") and hasattr(block, "block_type"):
        # Unbound stream child (value.raw_data / .block_type)
        return {"type": block.block_type, "value": block.raw_data}
    if hasattr(block, "value") and hasattr(block, "block_type"):
        try:
            from wagtail.rich_text import RichText

            value = block.value
            if isinstance(value, RichText):
                value = value.__html__()
            elif hasattr(value, "raw_data"):
                value = value.raw_data
            elif hasattr(value, "__html__"):
                value = value.__html__()
            elif hasattr(value, "all"):
                # nested StreamValue
                value = [_block_to_dict(child) for child in value]
            elif hasattr(value, "__iter__") and not isinstance(value, (str, bytes)):
                value = [
                    _block_to_dict(child) if hasattr(child, "block_type") else child
                    for child in value
                ]
            return {"type": block.block_type, "value": value}
        except Exception:
            return {"type": block.block_type, "value": None}
    return {"type": "unknown", "value": None}


def page_to_dict(page) -> dict:
    """Serialise a dynamic page's stream content to a plain dict.

    Returns ``{"blocks": [...], "page": {...}}``; the render road reads the
    ``blocks`` key.
    """
    result: dict = {"blocks": [], "page": {}}
    if page is None:
        return result

    result["page"] = {
        "id": getattr(page, "id", None),
        "title": getattr(page, "title", ""),
        "slug": getattr(page, "slug", ""),
        "url": page.get_url() if hasattr(page, "get_url") else None,
    }

    for field_name in ("body", "head", "content"):
        stream = getattr(page, field_name, None)
        if stream is None:
            continue
        try:
            for child in stream:
                block = _block_to_dict(child)
                block["field"] = field_name
                result["blocks"].append(block)
        except Exception:
            continue

    return result
