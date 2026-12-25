"""
Custom Platforms Landing API endpoints — all data served from Wagtail/django-fusion.

Endpoints:
    GET /apis/site/settings/   — branding, social links, footer
    GET /apis/navigation/      — nav links from published pages
    GET /apis/contact/         — contact methods
    GET /apis/pages/<slug>/    — page data (JSON)
    GET /apis/pages/<slug>/data/ — page data with fusion encoding

Mirrors structa-lms's /apis/ pattern but trimmed to landing needs.
"""

import copy
import json
import logging
import re

from django.http import JsonResponse
from django.shortcuts import render
from django.utils.html import strip_tags
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.http import require_GET
from wagtail.models import Page

logger = logging.getLogger(__name__)


# ── Fusion Render Mode (django-fusion settings config) ─────────────────────

def get_effective_render_first(request=None) -> bool:
    """Return the effective ``fusion_render_first`` preference.

    Thin wrapper over django-fusion's canonical ``resolve_render_first``
    chain (``X-Fusion-Render-First`` header → explicit session preference →
    the ``FUSION_RENDER_FIRST`` setting).

    ``True``  → “fusion render first” — Django renders finished HTML.
    ``False`` → “data APIs” — the client renders from /apis/* JSON.
    """
    from django_fusion.routes.rendering.render_mode import resolve_render_first

    return resolve_render_first(request)


def brand_api(request):
    """GET /apis/brand/ — the brand kit boards, one per live product.

    Single source for the /brand/ page AND the product-tooltip brand modal:
    each board carries the product card (title, href, logo, tagline) plus the
    brandkit story (essence, metaphor, construction, voice, palette swatches
    pre-resolved to CSS).
    """
    from apps.pages.brand_spec import get_brand_boards
    from apps.pages.models import BrandPage

    try:
        boards = get_brand_boards(brand_page=BrandPage.objects.first())
    except Exception:
        logger.exception("brand_api error")
        boards = []
    return JsonResponse({"boards": boards})


def render_mode_api(request):
    """GET /apis/render-mode/ — report the active fusion render mode.

    Lets operators (and the frontend) switch between and verify the two
    content delivery options:

    .. code-block:: json

        {
          "fusion_render_first": true,
          "mode": "fusion-render",
          "content": {"html": "/about/", "data": "/apis/pages/about/"}
        }

    The ``X-Fusion-Render-First: true|false`` request header overrides the
    configured default for a single request.
    """
    render_first = get_effective_render_first(request)
    return JsonResponse(
        {
            "fusion_render_first": render_first,
            "mode": "fusion-render" if render_first else "data-api",
            "content": {
                "html": "/about/",
                "data": "/apis/pages/about/",
            },
        }
    )


# ── Site Settings ───────────────────────────────────────────────────────────

def site_settings_api(request):
    """GET /apis/site/settings/ — branding, social links, footer content.

    Returns all Wagtail-managed site identity data consumed by the
    Astro frontend (Header, Footer, Layout components).
    """
    from apps.content.models.settings import SiteSettings, catalog_currency

    try:
        settings = SiteSettings.for_request(request)
    except Exception:
        settings = None

    # Social links
    social_links = []
    try:
        from apps.content.models.settings import SocialLink
        social_links = [
            {
                "platform": s.platform,
                "label": s.label or s.get_platform_display(),
                "url": s.url,
                "icon_class": s.icon_class or f"fab fa-{s.platform}",
            }
            for s in SocialLink.objects.filter(is_active=True).order_by("sort_order")
        ]
    except Exception:
        pass

    # Footer link groups
    footer_groups = []
    if settings:
        try:
            for group in settings.footer_link_groups.all().order_by("sort_order"):
                footer_groups.append({
                    "title": group.title,
                    "links": [
                        {"label": link.label, "url": link.url}
                        for link in group.links.all().order_by("sort_order")
                    ],
                })
        except Exception:
            pass

    # Logo URL
    logo_url = None
    if settings and settings.logo:
        try:
            logo_url = settings.logo.get_rendition("height-60").url
        except Exception:
            pass

    data = {
        # ── Brand ──
        "site_name": settings.site_name if settings else "Custom Platforms",
        "site_tagline": settings.site_tagline if settings else "",
        "logo_url": logo_url,
        "favicon_url": _get_rendition_url(settings, "favicon", "width-32") if settings else None,
        # ── SEO ──
        "meta_description": getattr(settings, "meta_description", "") if settings else "",
        "meta_keywords": getattr(settings, "meta_keywords", "") if settings else "",
        "meta_author": getattr(settings, "meta_author", "Mahmoud Ezzat") if settings else "Mahmoud Ezzat",
        "og_image_url": _get_rendition_url(settings, "og_image", "width-1200") if settings else None,
        "twitter_handle": getattr(settings, "twitter_handle", "") if settings else "",
        # ── Analytics ──
        "analytics_provider": getattr(settings, "analytics_provider", "") if settings else "",
        "google_tag_manager_id": getattr(settings, "google_tag_manager_id", "") if settings else "",
        "google_analytics_id": getattr(settings, "google_analytics_id", "") if settings else "",
        # ── Navigation ──
        "nav_show_home": getattr(settings, "nav_show_home", True) if settings else True,
        "nav_show_contact": getattr(settings, "nav_show_contact", True) if settings else True,
        "nav_cta_label": getattr(settings, "nav_cta_label", "Get Started") if settings else "Get Started",
        # The header CTA points at a real page (contact) — a bare /#cta anchor
        # would dead-end on pages without a CTA section (APPEND_SLASH=False).
        "nav_cta_url": getattr(settings, "nav_cta_url", "/contact/") if settings else "/contact/",
        # ── Footer ──
        "footer_description": settings.footer_description if settings else "",
        "footer_address": settings.footer_address if settings else "",
        "footer_phone": settings.footer_phone if settings else "",
        "footer_email": settings.footer_email if settings else "",
        "footer_copyright": settings.footer_copyright if settings else "\u00a9 2026 custom-platform",
        "footer_text_secondary": getattr(settings, "footer_text_secondary", "") if settings else "",
        "newsletter_prompt": getattr(settings, "newsletter_prompt", "") if settings else "",
        # ── Announcement banner ──
        "footer_banner_enabled": getattr(settings, "footer_banner_enabled", False) if settings else False,
        "footer_banner_text": getattr(settings, "footer_banner_text", "") if settings else "",
        "footer_banner_style": getattr(settings, "footer_banner_style", "") if settings else "",
        # NOTE: brand colours, theme (mode/font/radius/density) and the chat
        # widget are intentionally absent — those SiteSettings fields were
        # commented out 2026-09-30 (design-law drift / no runtime). The design
        # tokens in frontend/src/styles/globals.css own the substrate.
        # ── Commerce ──
        "currency": catalog_currency(),
        # ── App store ──
        "google_play_url": getattr(settings, "google_play_url", "") if settings else "",
        "apple_store_url": getattr(settings, "apple_store_url", "") if settings else "",
        # ── Legal ──
        "privacy_policy_url": settings.privacy_policy_url if settings else "/privacy",
        "terms_of_use_url": settings.terms_of_use_url if settings else "",
        # ── Social & footer groups ──
        "social_links": social_links,
        "footer_link_groups": footer_groups,
    }
    return JsonResponse(data)


# ── Navigation ──────────────────────────────────────────────────────────────

def navigation_api(request):
    """GET /apis/navigation/?path=/<current page>/ — nav links for a page.

    Uses ``core.site.get_nav_items()`` — the ONE nav builder — so the Astro
    header receives exactly what the Django road renders: Wagtail navigation,
    ``show_in_nav`` filtering, translated labels and the page-path rule that
    hides the redundant "Home" item on the home page itself.

    The caller passes the page it is rendering as ``?path=/...`` because this
    endpoint's own request path (``/apis/navigation/``) says nothing about the
    page. Without it the full list is returned, as before.

    Falls back to walking the Wagtail page tree if the Module class is
    unavailable.
    """
    page_path = (request.GET.get("path") or "").strip() or None
    try:
        from core.site import get_nav_items

        nav_items = get_nav_items(request, page_path=page_path)
    except Exception:
        logger.exception("navigation_api get_nav_items failed — using the page tree")
        from core.site import hide_home_link

        nav_items = hide_home_link(_navigation_from_wagtail_tree(request), page_path)

    # The events calendar is retired: /events/ redirects to /courses/ on the
    # frontend road, so it must not be injected into the header from the
    # events app. The header is the Wagtail navigation contract alone.

    language = _requested_content_language(request)
    return JsonResponse({
        "nav_items": nav_items,
        "language": language,
        "available_languages": _supported_language_codes(),
    })


@ensure_csrf_cookie
def content_languages_api(request):
    """GET /apis/content/languages/ — editorial languages and coverage.

    The language catalog is a seeded, admin-editable ``SiteLanguage`` snippet
    (mirroring the Astro ``LANG_META`` table). If the snippet is empty or
    unavailable (fresh DB before seeding), a static en/ar fallback is served so
    the switcher never loses the editorial languages.
    """
    from apps.content.models.languages import SiteLanguage
    from apps.content.models.translations import PageTranslation

    try:
        languages = [lang.as_dict() for lang in SiteLanguage.active().order_by("sort_order", "code")]
    except Exception:
        logger.exception("content_languages_api SiteLanguage query failed")
        languages = []

    if not languages:
        # The settings catalog is only a bootstrap contract. Once Wagtail
        # SiteLanguage rows are seeded, those editor-managed rows are returned.
        from django_fusion.core.middlewares.language import language_context

        languages = [
            {
                "code": item["code"],
                "name": item["name"],
                "native": item["name_local"],
                "dir": item["dir"],
                "flag": "",
            }
            for item in language_context(request).get("languages", [])
        ]

    # Coverage is reported for every advertised language. Only seeded Arabic
    # and explicit English overlays have editorial records today; other
    # languages intentionally fall back to canonical Wagtail content until an
    # editor adds translations.
    pages = Page.objects.live().filter(depth__gt=1)
    coverage = {
        language["code"]: PageTranslation.objects.filter(
            page__in=pages,
            language=language["code"],
        ).count()
        for language in languages
    }
    from django_fusion.core.middlewares.language import language_context

    context = language_context(request)
    return JsonResponse({
        "languages": languages,
        "coverage": coverage,
        "ui_languages": [lang["code"] for lang in languages],
        "language": context["language"],
        "default_language": context["default_language"],
        "session_key": context["session_key"],
        "cookie_name": context["cookie_name"],
    })


def _navigation_from_wagtail_tree(request):
    """Fallback: walk the Wagtail page tree for navigation items."""
    nav_items = []
    try:
        from apps.pages.models import HomePage
        home = HomePage.objects.first()
        if home:
            nav_items.append({"label": home.title, "href": "/", "active": request.path == "/", "children": []})
            for child in home.get_children().live().order_by("title"):
                show = getattr(child.specific, "show_in_nav", True)
                if not show:
                    continue
                nav_items.append({
                    "label": child.title,
                    "href": f"/{child.slug}/",
                    "active": request.path.startswith(f"/{child.slug}/"),
                    "children": [],
                })
    except Exception:
        pass

    if not nav_items:
        nav_items = [
            {"label": "Home", "href": "/", "active": request.path == "/", "children": []},
            {"label": "Awards", "href": "/products/", "active": False, "children": []},
            {"label": "Services", "href": "/services/", "active": False, "children": []},
            {"label": "Benefits", "href": "/services/benefits/", "active": False, "children": []},
            {"label": "About", "href": "/about/", "active": False, "children": []},
            {"label": "FAQ", "href": "/faq/", "active": False, "children": []},
            {"label": "Contact", "href": "/contact/", "active": False, "children": []},
        ]

    return nav_items


# ── Contact ─────────────────────────────────────────────────────────────────

def contact_payload(page=None) -> dict:
    """Contact methods + form copy/topics from a Wagtail ContactPage.

    One contract for both roads: the JSON API and the server-rendered contact
    template read the same payload, so the form can never drift from the
    Astro ContactForm.
    """
    try:
        if page is None:
            from apps.pages.models import ContactPage

            page = ContactPage.objects.first()
        if page and page.contact:
            for block in page.contact:
                if block.block_type == "contact":
                    methods = []
                    for method in block.value.get("methods", []):
                        # A chosen page wins over the manual link (mailto:/tel:/
                        # URLs still work when no page is picked).
                        chosen_page = method.get("page")
                        href = method.get("href", "")
                        if chosen_page is not None:
                            href = href or getattr(chosen_page, "url", "") or ""
                        methods.append({
                            "type": method.get("method_type", "email"),
                            "label": method.get("label", ""),
                            "value": method.get("value", ""),
                            "href": href,
                        })
                    return {
                        "title": block.value.get("title", "Get in touch"),
                        "description": block.value.get("description", ""),
                        "methods": methods,
                        "form_title": block.value.get("form_title", "Send us a message"),
                        "form_description": block.value.get("form_description", ""),
                        "topics": [str(t) for t in block.value.get("topics", [])],
                    }
    except Exception:
        logger.exception("contact_payload failed")

    # Fallback
    return {
        "title": "Get in touch",
        "description": "Have a question or want to work with us? Send a message.",
        "methods": [
            {"type": "email", "label": "Email", "value": "operit.softwares@gmail.com", "href": "mailto:operit.softwares@gmail.com"},
            {"type": "address", "label": "GitHub", "value": "github.com/mammhoud", "href": "https://github.com/mammhoud"},
            {"type": "hours", "label": "Portfolio", "value": "mammhoud.github.io", "href": "https://mammhoud.github.io"},
            {"type": "address", "label": "LinkedIn", "value": "linkedin.com/in/mammhoud", "href": "https://linkedin.com/in/mammhoud"},
        ],
        "form_title": "Send us a message",
        "form_description": "Fill out the form and our team will get back to you.",
        "topics": [],
    }


def contact_api(request):
    """GET /apis/contact/ — contact methods + form topics from Wagtail ContactPage."""
    return JsonResponse(contact_payload())


# ── Page Data ────────────────────────────────────────────────────────────────

import wagtail.blocks


def _stream_to_plain(value, keep_pages=False):
    """Recursively convert Wagtail StreamField values to plain JSON-serializable
    Python dicts/lists. Handles StructValue/ListValue from wagtail.blocks and
    resolves PageChooserBlock values to ``{id, title, url}`` dicts.

    With ``keep_pages=True`` PageChooserBlock values reduce to their primary
    key so a merged overlay can be re-hydrated through ``Block.to_python``
    (which resolves pks back to Page instances) instead of the JSON dict
    shape."""
    if isinstance(value, Page):
        # PageChooserBlock value — expose id/title/url so JSON keeps working.
        if keep_pages:
            return value.pk
        try:
            return {"id": value.pk, "title": value.title, "url": value.url}
        except Exception:
            return {"id": value.pk, "title": value.title, "url": ""}
    if hasattr(value, 'items') and hasattr(value, 'get'):
        # StructValue or dict-like
        return {k: _stream_to_plain(v, keep_pages) for k, v in value.items()}
    if hasattr(value, '__iter__') and not isinstance(value, (str, bytes)):
        # ListValue or list-like
        return [_stream_to_plain(v, keep_pages) for v in value]
    return value


def _button_to_dict(btn) -> dict | None:
    """Serialize a ButtonBlock StructValue (label/href/page/style) to a dict.

    A chosen page resolves to its live URL; the label falls back to the page
    title (the button's visible header) when the editor left it empty.
    """
    if not btn:
        return None
    label = btn.get("label") or ""
    href = btn.get("href") or ""
    style = btn.get("style") or "primary"
    page = btn.get("page")
    page_dict = None
    if page is not None:
        try:
            page_dict = {"id": page.pk, "title": page.title, "url": page.url}
        except Exception:
            page_dict = None
        if page_dict and page_dict.get("url"):
            href = href or page_dict["url"]
            label = label or page_dict["title"]
    return {"label": label, "href": href, "style": style, "page": page_dict}


def _normalize_page_links(value):
    """Recursively promote serialized PageChooserBlock values to href keys.

    ``_stream_to_plain`` turns a chosen page into ``{id, title, url}``.
    Editors may pick a page instead of typing a URL, so ``page`` → ``href``
    and ``<name>_page`` → ``<name>_href``; the page title fills an empty
    label. Applies to nested dicts/lists so section item lists (pricing
    tiers, editions, services, blog posts) are covered too.
    """
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                _normalize_page_links(item)
        return value
    if not isinstance(value, dict):
        return value
    for key, item in list(value.items()):
        if isinstance(item, list):
            for sub in item:
                if isinstance(sub, dict):
                    _normalize_page_links(sub)
            continue
        if isinstance(item, dict) and item.get("url"):
            if key == "page":
                value["href"] = value.get("href") or item["url"]
                value["label"] = value.get("label") or item.get("title")
            elif key.endswith("_page"):
                base = key[: -len("_page")]
                value[f"{base}_href"] = value.get(f"{base}_href") or item["url"]
                value[f"{base}_label"] = value.get(f"{base}_label") or item.get("title")
            elif key.endswith("_post"):
                # SnippetBlock.related_post → related_post_href/title so the
                # Astro road can render a deep-dive link card from the API.
                value[f"{key}_href"] = value.get(f"{key}_href") or item["url"]
                value[f"{key}_title"] = value.get(f"{key}_title") or item.get("title")
    return value


def _get_wagtail_page(slug: str, page_type: str | None = None):
    """Retrieve a live Wagtail page by slug, optionally narrowed by model type."""
    normalized = slug.strip("/") or "home"
    try:
        queryset = Page.objects.live().filter(slug=normalized)
        if page_type:
            queryset = queryset.filter(content_type__model=page_type.lower())
        return queryset.first()
    except Exception:
        return None


# Section blocks whose nested *item list* is exposed directly on the page
# payload. The Astro frontend maps items ("Open-source repos", a feature card,
# a testimonial, an FAQ entry), so stats/features/testimonials/faq (and
# services/process/blog) are flattened to their item lists. ``projects`` stays
# block-level because each block is already one project card; ``pricing`` stays
# block-level because each block carries a ``tiers`` list (the frontend
# flattens it when it needs a plan array).
SECTION_ITEM_LIST_KEYS = {
    "stats": "stats",
    "features": "features",
    "testimonials": "testimonials",
    "faq": "items",
    "services": "services",
    "process": "steps",
    "blog": "posts",
    "tech": "items",
    "editions": "editions",
    "snippets": "snippets",
    "team": "members",
}


def _page_to_dict(page) -> dict:
    """Serialize a Wagtail page to a frontend-consumable dict.

    This is the canonical English/base representation. Locale overlays are
    applied by ``page_data_api`` after serialization so every caller retains a
    predictable fallback payload.
    """
    from apps.content.blocks import SECTION_STACK_FIELDS
    from apps.pages.models import (
        AboutPage,
        BlogPostPage,
        FeaturesPage,
        ProductPage,
        ProductsPage,
        ShopPage,
    )

    is_blog_post = isinstance(page, BlogPostPage)
    data = {
        "id": page.pk,
        "slug": page.slug if hasattr(page, "slug") and page.slug else "home",
        "title": page.title,
        "type": page.__class__.__name__,
        "show_in_nav": bool(getattr(page, "show_in_nav", True)),
        "seo_title": getattr(page, "seo_title", "") or page.title,
        "search_description": getattr(page, "search_description", ""),
    }

    # ProductPage category — lets the detail hero label the catalog section.
    if hasattr(page, "get_category_display"):
        data["category"] = page.get_category_display().lower()

    # DisplayModeMixin — page / modal / both surfacing option. Any page type
    # carrying the mixin (BrandPage, ProductPage, TeamPage) exposes it, so
    # every render road sees the same field. The default ("both") is always
    # truthy, so the key is present whenever the page has the mixin.
    if hasattr(page, "display_mode") and page.display_mode:
        data["display_mode"] = page.display_mode

    # BrandPage palette overrides — editor-authored hex swatches per product
    # slug, so the Astro /brand/ road applies the same overrides as the
    # backend boards (get_brand_boards). Absent when no overrides are set.
    if page.__class__.__name__ == "BrandPage":
        overrides = page.get_palette_overrides()
        if overrides:
            data["palette_overrides"] = overrides

    # ShopPage storefront — the Product snippet cards (same flattening the
    # /apis/shop/ endpoint returns), so the Astro shop road renders the
    # identical catalog without a second round-trip.
    if isinstance(page, ShopPage):
        data["shop_items"] = page.get_shop_items()

    # ProductPage catalog fields — logo, tagline, status, hidden flag.
    if hasattr(page, "logo_style"):
        data["logo_style"] = page.logo_style
        data["status"] = page.status
        data["hidden"] = bool(page.hidden)
    if hasattr(page, "version") and page.version:
        data["version"] = page.version
    if hasattr(page, "tagline") and page.tagline:
        data["tagline"] = page.tagline

    # Hero
    if hasattr(page, "hero") and page.hero:
        for block in page.hero:
            if block.block_type == "hero":
                hero_val = block.value
                data["hero"] = {
                    "badge": hero_val.get("badge", ""),
                    "title": hero_val.get("title", page.title),
                    "accent": hero_val.get("accent", ""),
                    "subtitle": hero_val.get("subtitle", ""),
                    "primary_cta": _button_to_dict(hero_val.get("primary_cta")),
                    "secondary_cta": _button_to_dict(hero_val.get("secondary_cta")),
                    "trusted_by": hero_val.get("trusted_by", ""),
                }
                break

    # CTA
    if hasattr(page, "cta") and page.cta:
        for block in page.cta:
            if block.block_type == "cta":
                cta_val = block.value
                data["cta"] = {
                    "title": cta_val.get("title", ""),
                    "subtitle": cta_val.get("subtitle", ""),
                    "primary_cta": _button_to_dict(cta_val.get("primary_cta")),
                    "secondary_cta": _button_to_dict(cta_val.get("secondary_cta")),
                }
                break

    # Body (RichText)
    if hasattr(page, "body") and page.body:
        data["body"] = str(page.body)

    # Delivery phase / prompt metadata and hierarchy.
    if page.__class__.__name__ == "PhasePage":
        data["phase_number"] = page.phase_number
        data["phase_label"] = page.get_phase_label_display()
        data["outcomes"] = [line.strip() for line in page.outcomes.splitlines() if line.strip()]
        data["prompts"] = [
            {
                "slug": child.slug,
                "title": child.title,
                "href": f"/services/phases/{page.slug}/prompts/{child.slug}/",
            }
            for child in page.get_children().live().specific()
        ]
    elif page.__class__.__name__ == "PromptPage":
        data["prompt"] = page.prompt
        data["context"] = str(page.context) if page.context else ""
        data["output"] = str(page.output) if page.output else ""
        data["tool"] = page.tool
        parent = page.get_parent().specific
        data["phase"] = {
            "title": parent.title,
            "slug": parent.slug,
            "href": f"/services/phases/{parent.slug}/",
        }

    # Blog post meta (BlogPostPage) — category, date, read time, excerpt.
    # The date is serialized as an ISO string so the frontend renders it
    # without a client-side date dependency.
    for field_name in ("category", "read_time", "excerpt"):
        value = getattr(page, field_name, "")
        if value:
            data[field_name] = str(value)
    if getattr(page, "post_date", None):
        data["post_date"] = page.post_date.isoformat()
    # BlogPostPage hero screenshot — the optional image under the post hero.
    if getattr(page, "hero_screenshot_url", ""):
        data["hero_screenshot_url"] = page.hero_screenshot_url

    # Section stack fields (stats, features, testimonials, pricing, faq, projects).
    # Code sections are a BlogPostPage-only contract: legacy ProductPage data
    # remains stored for compatibility, but never enters a public non-post
    # payload or render path.
    section_fields = SECTION_STACK_FIELDS
    if not is_blog_post:
        section_fields = [field for field in section_fields if field != "snippets"]
    # Only real StreamFields are serialized here — same-named plain fields
    # (e.g. PhasePage.outcomes, a TextField with its own handling below)
    # must never enter the block loop.
    from wagtail.fields import StreamField as WagtailStreamField

    def _is_stream_field(name: str) -> bool:
        try:
            return isinstance(page._meta.get_field(name), WagtailStreamField)
        except Exception:
            return False

    section_fields = [name for name in section_fields if _is_stream_field(name)]
    # Block-level section headings (eyebrow/title/description) in document
    # order. The flattened item lists below drop these by design; the Astro
    # road reads ``sections`` for headings so no section title stays
    # hardcoded in the frontend. Additive — existing keys are untouched.
    sections: list[dict] = []
    for field_name in section_fields:
        if hasattr(page, field_name):
            field_val = getattr(page, field_name)
            if field_val:
                items = []
                for block in field_val:
                    block_data = _stream_to_plain(block.value)
                    if isinstance(block_data, dict):
                        head = {
                            key: block_data.get(key, "")
                            for key in ("eyebrow", "title", "description")
                        }
                        if any(head.values()):
                            sections.append(
                                {"field": field_name, "block": block.block_type, **head}
                            )
                    if not isinstance(block_data, dict):
                        items.append(block_data)
                        continue
                    # Resolve PageChooserBlock values (page/cta_page) to hrefs
                    # before flattening so both frontends keep the plain href
                    # contract even when an editor picked an internal page.
                    _normalize_page_links(block_data)
                    # Flatten section blocks to their item list (see
                    # SECTION_ITEM_LIST_KEYS); keep projects/pricing block-level.
                    item_key = SECTION_ITEM_LIST_KEYS.get(block.block_type)
                    nested = block_data.get(item_key) if item_key else None
                    if isinstance(nested, list):
                        items.extend(nested)
                    else:
                        block_data["type"] = block.block_type
                        items.append(block_data)
                if items:
                    data[field_name] = items
    if sections:
        data["sections"] = sections

    # Product detail pages use edition captures as their public visual
    # preview gallery. Keep the legacy field stored in Wagtail for
    # migrations/history, but remove it from the public product payload so
    # clients cannot accidentally render code blocks again.
    if isinstance(page, ProductPage):
        data.pop("snippets", None)
        data["editions"] = page.get_editions()
        data["preview_gallery"] = page.get_preview_gallery()

    # Services delivery phases — nested Wagtail documents exposed to the
    # Astro services page without a second content source.
    if page.__class__.__name__ == "ServicesPage":
        data["phases"] = [
            {
                "id": child.pk,
                "slug": child.slug,
                "title": child.title,
                "phase_number": child.phase_number,
                "phase_label": child.get_phase_label_display(),
                "href": f"/services/phases/{child.slug}/",
            }
            for child in page.get_children().live().specific()
            if child.__class__.__name__ == "PhasePage"
        ]

    # Product listing (ProductsPage) — one card per live ProductPage child.
    # The home document also exposes the catalog so every Astro road can render
    # the same backend-owned product cards without a second content source.
    if hasattr(page, "get_product_cards"):
        product_cards = page.get_product_cards()
        if product_cards:
            data["products"] = product_cards
    elif page.__class__.__name__ == "HomePage":
        from apps.pages.models import ProductsPage

        products_page = ProductsPage.objects.first()
        if products_page:
            # Home preview grid is curated — subproducts (vResume) stay
            # catalog-only and never appear on the homepage cards.
            product_cards = products_page.get_product_cards(for_home=True)
            if product_cards:
                data["products"] = product_cards
        # Single webinar teaser for the data-API road — one quiet link card
        # into /webinars/. Mirrors the Django road partial (page_content.html)
        # so both roads carry the same once-only teaser; the static Astro
        # home never renders a second copy.
        data["learning_teaser"] = {
            "kicker": "[ WEBINARS / LIBRARY ]",
            "title": "Live and recorded sessions on the stack that ships \u2014 the webinar library",
            "href": "/webinars/",
            "cta": "Browse the library",
        }

    # Contact section
    if hasattr(page, "contact") and page.contact:
        contact_blocks = []
        for block in page.contact:
            block_data = _stream_to_plain(block.value)
            if isinstance(block_data, dict):
                _normalize_page_links(block_data)
                block_data["type"] = block.block_type
            contact_blocks.append(block_data)
        if contact_blocks:
            data["contact"] = contact_blocks

    return data


def _apply_fragment_headers(request, response, page, context):
    """Echo the fragment contract options as HTMX response headers.

    The swap target/swap/push-url values come from the contract
    (``apps.handlers.fragments``), so the endpoint never hard-codes them:

    * ``HX-Retarget`` — only when the caller requested a different region. The
      Astro shell and the Django shell both render ``#page-region``.
    * ``HX-Reswap``  — the declared swap strategy (``innerHTML``).
    * ``HX-Push-Url``— the page's canonical URL. Links point at the fragment
      endpoint (``/fragment/pages/<slug>/``), so without this the address bar
      would show the endpoint instead of the real page.
    """
    options = context.get("fusion_fragment") or {}
    if str(request.headers.get("HX-Request", "")).lower() != "true":
        return response

    target = options.get("target")
    requested_target = (request.headers.get("HX-Target") or "").lstrip("#")
    if target and requested_target and f"#{requested_target}" != target:
        response["HX-Retarget"] = target
    swap = options.get("swap")
    if swap:
        response["HX-Reswap"] = swap
    canonical = getattr(page, "url", "") or request.path
    if options.get("push_url") and canonical:
        response["HX-Push-Url"] = canonical
    name = options.get("name")
    if name:
        response["X-Fusion-Fragment"] = str(name)
    return response


def page_fragment_api(request, slug="home"):
    """GET /fragment/pages/<slug>/ — render one backend content fragment.

    The public Astro shell lives behind the frontend proxy, so a fragment
    request must not fetch ``/<slug>/`` directly: that would return the Astro
    document again. This endpoint deliberately renders the shared Django
    content partial and is safe to swap into an Astro shell.

    Fragment contract (declared once in ``apps.handlers.fragments``):

    * **args**    — the ``<slug>`` Wagtail page slug; ``?fragment=<name>``
      selects an alternate view over the same page (e.g. ``services_benefits``
      renders the benefits document).
    * **options** — swap target / swap / push-url, echoed as ``HX-*`` response
      headers for HTMX (see :func:`_apply_fragment_headers`).
    * **context** — ``build_page_context`` — the exact context the full
      document renders under (localization, nav, breadcrumbs, per-page
      extras), so the two roads cannot drift.
    """
    page = _get_wagtail_page(slug)
    if page is None:
        return JsonResponse({"error": "Page not found"}, status=404)
    specific = page.specific

    from apps.handlers.fragments import build_page_context, spec_for, spec_for_name

    spec = spec_for_name(request.GET.get("fragment")) or spec_for(specific)
    fragment_context = build_page_context(request, specific, spec=spec)
    # Astro embeds the fragment at build time. A build-time CSRF token can
    # never match the visitor's session, so the embedded road omits server-
    # rendered forms (the shop island owns cart mutations there). HTMX and
    # Django document requests keep the forms and get a live token.
    fragment_context["astro_embed"] = request.GET.get("embed") == "astro"
    template_name = (
        spec.fragment.replace(".", "/") + ".html"
        if spec is not None
        else "pages/fragments/page.html"
    )
    # SSE transport: when the client advertises ``Accept: text/event-stream``,
    # stream the rendered fragment as a single ``fragment`` event — the same
    # complete component the HTMX road swaps in. The minimal Astro shell
    # listens for this event instead of holding a static fallback.
    if "text/event-stream" in request.META.get("HTTP_ACCEPT", ""):
        from django.http import StreamingHttpResponse
        from django_fusion.plugins.htmx.sse import SSHTMXFragmentStreamer

        streamer = SSHTMXFragmentStreamer(request, template_name, fragment_context)
        return StreamingHttpResponse(streamer.stream(), content_type="text/event-stream")

    response = render(request, template_name, fragment_context)
    return _apply_fragment_headers(request, response, specific, fragment_context)


def fragment_contract_api(request):
    """GET /apis/fragments/ — the fragment contract both shells consume.

    One JSON payload describing every page fragment: the swap options (target,
    swap, push-url), the endpoint template, the per-route endpoint map the
    Astro shell renders its HTMX navigation attributes from, and the context
    keys each fragment guarantees. Derived from ``apps.handlers.fragments``;
    validated by ``manage.py fragment_contract``.
    """
    from apps.handlers.fragments import contract_payload

    response = JsonResponse(contract_payload())
    response["Cache-Control"] = "public, max-age=300"
    return response


def _deep_merge(base: dict, overlay: dict) -> dict:
    """Merge nested translation overrides without mutating the base payload."""
    result = copy.deepcopy(base)
    for key, value in overlay.items():
        if isinstance(result.get(key), dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def _supported_language_codes() -> list[str]:
    """Return active Wagtail catalog codes, backed by shared Django settings."""
    try:
        from apps.content.models.languages import SiteLanguage

        rows = list(SiteLanguage.active().values_list("code", flat=True))
        if rows:
            return rows
    except Exception:
        logger.debug("SiteLanguage is not seeded yet", exc_info=True)
    from django_fusion.core.middlewares.language import configured_language_codes

    return list(configured_language_codes())


def _requested_content_language(request) -> str:
    """Resolve the same query/session/cookie/header/default language as Fusion."""
    from django_fusion.core.middlewares.language import resolve_language

    return resolve_language(request)


def _apply_page_translation(page, data: dict, language: str) -> dict:
    """Apply an optional PageTranslation overlay and expose locale metadata."""
    from apps.content.models.translations import PageTranslation
    from apps.pages.models import BlogPostPage

    requested_translation = PageTranslation.for_page(page, language)
    translation = requested_translation
    if translation is None and language != "en":
        # Arabic may be partial; English is the explicit final fallback.
        translation = PageTranslation.for_page(page, "en")
    if translation is not None:
        overrides = translation.as_overrides()
        if overrides.get("body"):
            overrides["body"] = strip_tags(overrides["body"])
        data = _deep_merge(data, overrides)
    # Only blog posts may expose code snippets. Product detail pages never
    # expose legacy code snippets, including when a translated override was
    # authored before the visual gallery migration.
    if not isinstance(page, BlogPostPage):
        data.pop("snippets", None)
    if page.__class__.__name__ == "ProductPage":
        # Preserve translated edition fields while filling the stable routing
        # and media contract from the canonical edition records.
        canonical_editions = {
            str(edition.get("name", "")).casefold(): edition
            for edition in page.get_editions()
        }
        localized_editions = data.get("editions", [])
        if isinstance(localized_editions, list):
            for edition in localized_editions:
                if not isinstance(edition, dict):
                    continue
                canonical = canonical_editions.get(str(edition.get("name", "")).casefold(), {})
                for key in ("preview_href", "preview_images", "tier", "featured"):
                    if key not in edition and key in canonical:
                        edition[key] = copy.deepcopy(canonical[key])
        data["preview_gallery"] = page.get_preview_gallery()
    data["language"] = language
    data["available_languages"] = _supported_language_codes()
    if requested_translation is not None:
        data["translation_source"] = "model"
    elif translation is not None:
        data["translation_source"] = "fallback"
    else:
        data["translation_source"] = "canonical"
    data["translation_language"] = translation.language if translation is not None else "en"
    return data


def page_data_api(request, slug):
    """GET /apis/pages/<slug>/ — full page data as JSON.

    ``?lang=en|ar`` selects the editorial overlay. Missing Arabic fields fall
    back to the canonical Wagtail content, so partial translations never blank
    a page. The same response contract is used by Astro and other clients.
    """
    page = _get_wagtail_page(slug)
    if page is None:
        return JsonResponse({"error": "Page not found"}, status=404)

    try:
        data = _apply_page_translation(
            page.specific,
            _page_to_dict(page.specific),
            _requested_content_language(request),
        )
        return JsonResponse(data)
    except Exception as exc:
        logger.exception("page_data_api error for slug=%s", slug)
        return JsonResponse({"error": str(exc)}, status=500)


def _get_rendition_url(settings_obj, field_name: str, filter_spec: str) -> str | None:
    """Safely get a Wagtail image rendition URL from a settings field."""
    if not settings_obj:
        return None
    image = getattr(settings_obj, field_name, None)
    if image:
        try:
            return image.get_rendition(filter_spec).url
        except Exception:
            pass
    return None


# ── Assets ──────────────────────────────────────────────────────────────────

def assets_api(request):
    """GET /apis/assets/ — unified asset manifest for frontend bundler integration.

    Single source of truth for both render roads: configured FUSION_ASSETS
    (CSS/fonts/preconnect) are merged with generated webpack bundle links
    (from bundles.json) by django-fusion's ``load_merged_asset_manifest()``,
    so the Django template tags (fusion_top_assets / fusion_bottom_assets)
    and the Astro frontend emit the same bundle URLs. ``fusion_render_first``
    reports the effective render mode for the frontend road switch.
    """
    from django.conf import settings as django_settings
    from django_fusion.config.assets import get_asset_pipeline_options
    from django_fusion.config.manifest import load_merged_asset_manifest

    try:
        opts = get_asset_pipeline_options()
    except Exception:
        opts = None

    merged = load_merged_asset_manifest()
    top = merged.get("top") or {}
    bottom = merged.get("bottom") or {}
    webpack = merged.get("webpack") or {}

    data = {
        "version": str(merged.get("version", 1)),
        "static_url": getattr(django_settings, "STATIC_URL", "/static/"),
        "fusion_render_first": get_effective_render_first(request),
        "enabled": opts.enabled if opts else True,
        "webpack_enabled": bool(webpack.get("enabled", opts.webpack_enabled if opts else False)),
        "webpack_bundle_dir": str(webpack.get("bundle_dir", "") or (opts.webpack_bundle_dir if opts else "")),
        "top": {
            "preconnect": top.get("preconnect") or [],
            "fonts": top.get("fonts") or [],
            "css": top.get("css") or [],
            "inline_css": top.get("inline_css") or [],
        },
        "bottom": {
            "js": bottom.get("js") or [],
            "inline_js": bottom.get("inline_js") or [],
        },
        "fonts": top.get("fonts") or [],
        "preconnect": top.get("preconnect") or [],
    }
    return JsonResponse(data)


def get_home_courses():
    """Return the bounded, annotated course queryset shared by both roads."""
    from django.db.models import Count, Q
    from plugins.learning.models import Course

    return (
        Course.objects.filter(is_published=True)
        .select_related("instructor")
        .annotate(
            _module_count=Count("modules", distinct=True),
            _lesson_count=Count(
                "modules__lessons",
                filter=Q(modules__lessons__is_active=True),
                distinct=True,
            ),
        )
        .order_by("-is_featured", "title")[:6]
    )


@require_GET
def courses_api(request):
    """GET /apis/courses/ — the public, published learning catalog.

    The dedicated ``/learning/`` catalog page and the data-API road consume
    this compact contract (the home entry page is hero + CTA only). Counts
    are annotated here so rendering several cards never creates one count
    query per course. ``?language=`` filters the catalog; every course
    carries the site currency (``SiteSettings.currency``).
    """
    courses = get_home_courses()
    language = (request.GET.get("language") or "").lower()
    if language:
        courses = [course for course in courses if (course.language or "") == language]
    from apps.content.models.settings import catalog_currency  # noqa: PLC0415

    currency = catalog_currency()
    return JsonResponse({
        "courses": [
            {
                "slug": course.slug,
                "title": course.title,
                "short_description": course.short_description,
                "difficulty": str(course.get_difficulty_display()),
                "language": course.language,
                "currency": currency,
                "duration_hours": str(course.duration_hours),
                "price": str(course.price),
                "is_free": course.is_free,
                "is_featured": course.is_featured,
                "has_certificate": course.has_certificate,
                "module_count": course.module_count,
                "lesson_count": course.lesson_count,
                "instructor": course.instructor.get_full_name() or course.instructor.get_username(),
                "href": course.get_absolute_url(),
            }
            for course in courses
        ],
        "language": language or None,
        "languages": _supported_language_codes(),
    })


def plugins_api(request):
    """GET /apis/plugins/ — plugin marketplace capability listing.

    Reports every declared product plugin (learning, ecomm, blog, portfolio)
    with its title, icon, URL prefix, capabilities and human-readable
    description. Powers the plugin marketplace surface: clients can list
    what capabilities exist, which plugins are enabled, and where each
    plugin mounts (``/<url_prefix>/`` or ``/components/<name>/…``).
    """
    from core.catalogue import PLUGINS, PLUGIN_ORDER, ROOT_MOUNTED, disabled_plugin_names

    disabled = disabled_plugin_names()
    plugins = []
    for name in PLUGIN_ORDER:
        entry = PLUGINS.get(name)
        if entry is None:
            continue
        plugins.append(
            {
                "name": entry.name,
                "title": str(entry.title),
                "icon": entry.icon,
                "url_prefix": entry.url_prefix,
                "capabilities": sorted(entry.capabilities),
                "description": str(entry.description),
                "enabled": name not in disabled,
                "root_mounted": entry.name in ROOT_MOUNTED,
            }
        )
    # Any plugins declared but not in PLUGIN_ORDER (appended at the end).
    for name, entry in PLUGINS.items():
        if name not in PLUGIN_ORDER:
            plugins.append(
                {
                    "name": entry.name,
                    "title": str(entry.title),
                    "icon": entry.icon,
                    "url_prefix": entry.url_prefix,
                    "capabilities": sorted(entry.capabilities),
                    "description": str(entry.description),
                    "enabled": name not in disabled,
                    "root_mounted": entry.name in ROOT_MOUNTED,
                }
            )
    return JsonResponse({"plugins": plugins, "count": len(plugins)})



def pricing_api(request):
    """GET /apis/pricing/ — every live, non-hidden product with its editions.

    Drives the tabbed /pricing/ page (Operit POS · Custom Platforms LMS · Loop · Operit CMS ·
    vResume): each product carries its slug, title, tagline, logo style,
    status and the edition list (name / price / period / tier / featured).
    Hidden products (ceptor-ai) are excluded.
    """
    try:
        from apps.pages.models import PricingPage

        page = PricingPage.objects.first()
        products = page.get_product_pricing() if page else []
        return JsonResponse({"products": products})
    except Exception:
        logger.exception("pricing_api error")
        return JsonResponse({"products": []})


@require_GET
@ensure_csrf_cookie
def shop_api(request):
    """GET /apis/shop/ — storefront payload for the Astro road.

    One round-trip carrying the published Product snippet cards plus the
    caller's cart summary (count/total/lines). Cart lines are session- or
    account-scoped (the ecomm ``Cart``), so the Astro cart island can render
    the same state the server-rendered cart page shows.
    """
    from apps.pages.models import ShopPage

    page = ShopPage.objects.first()
    items = page.get_shop_items() if page else []
    return JsonResponse({"items": items, **_ecomm_cart_state(request)})


def _ecomm_cart_state(request) -> dict:
    """Cart summary for JSON consumers — {count, total, currency, lines}.

    Anonymous visitors without a session get an empty cart without creating
    one (no session churn on page views); once a session key exists (the
    Astro road sends credentials) the ecomm cart is resolved read-only.
    """
    try:
        from plugins.ecomm.models import Cart

        session = getattr(request, "session", None)
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            cart = Cart.objects.filter(user=user).first()
        elif session is not None and session.session_key:
            cart = Cart.objects.filter(session_key=session.session_key).first()
        else:
            cart = None
        from apps.content.models.settings import catalog_currency  # noqa: PLC0415

        currency = catalog_currency()
        if cart is None:
            return {"cart": {"count": 0, "total": "0.00", "currency": currency, "lines": []}}
        lines = []
        for item in cart.items.select_related("product", "course"):
            if item.course_id is not None:
                lines.append({
                    "course_id": item.course_id,
                    "title": item.course.title,
                    "slug": item.course.slug,
                    "quantity": item.quantity,
                    "unit_price": str(item.unit_price()),
                    "line_total": str(item.unit_price() * item.quantity),
                })
                continue
            lines.append({
                "product_id": item.product_id,
                "title": item.product.title,
                "slug": item.product.slug,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price()),
                "line_total": str(item.unit_price() * item.quantity),
            })
        return {
            "cart": {
                "count": cart.count(),
                "total": str(cart.total()),
                "currency": cart.currency,
                "lines": lines,
            }
        }
    except Exception:
        logger.exception("ecomm cart state failed")
        return {"cart": {"count": 0, "total": "0.00", "currency": "USD", "lines": []}}


def products_api(request):
    """GET /apis/products/ — the Product snippet catalog with language filter.

    Editor-managed catalog-of-record (apps/content/models/products.py): each
    item carries title, slug, category, language, price and the unified
    currency from ``FUSION_DEFAULT_CURRENCY``. Supports ``?language=``,
    ``?category=`` and ``?q=`` filters so the frontend can filter the grid by
    language without a second content source. The rich ProductPage documents
    remain linked through each snippet's ``href``.
    """
    try:
        from apps.content.models.products import Product
        from apps.pages.models import ProductPage
    except Exception:
        logger.exception("products_api Product import failed")
        return JsonResponse({"products": []})

    qs = Product.objects.filter(is_published=True)
    # Hidden ProductPage documents stay catalog-only (direct link still
    # works), so their snippets never appear in the public catalog either.
    try:
        hidden_slugs = set(
            ProductPage.objects.filter(hidden=True).values_list("slug", flat=True)
        )
        if hidden_slugs:
            qs = qs.exclude(detail_slug__in=hidden_slugs).exclude(
                detail_slug="", slug__in=hidden_slugs
            )
    except Exception:
        logger.exception("products_api hidden-product filter failed")
    # Localise to the reader's language by default instead of returning every
    # language variant at once (the Arabic rows duplicate the English catalog).
    language = (request.GET.get("language") or _requested_content_language(request) or "en").lower()
    category = (request.GET.get("category") or "").lower()
    if category:
        qs = qs.filter(category=category)
    q = (request.GET.get("q") or "").strip()
    if q:
        qs = qs.filter(title__icontains=q)
    return JsonResponse({
        "products": [product.as_dict() for product in Product.catalog(language, rows=qs)],
        "language": language,
        "languages": _supported_language_codes(),
    })


def page_list_api(request):
    """GET /apis/pages/ — list of all published pages."""
    try:
        pages = []
        for p in Page.objects.live().filter(depth__gt=1).order_by("title"):
            specific_class = getattr(p, "specific_class", None)
            if specific_class is None:
                # Orphaned/stale content types (removed models, old seeds) —
                # skip rather than fail the whole list.
                continue
            pages.append({
                "id": p.pk,
                "slug": p.slug,
                "title": p.title,
                "type": specific_class.__name__,
            })
        return JsonResponse({"pages": pages, "total": len(pages)})
    except Exception:
        logger.exception("page_list_api error")
        return JsonResponse({"pages": [], "total": 0})


# ── Newsletter Subscribe ────────────────────────────────────────────────────

@ensure_csrf_cookie
def auth_status_api(request):
    """GET /apis/auth/status/ — auth state, learner entitlements, plugin menu.

    The account remains owned by allauth; learning only contributes a compact
    summary for the shared Astro header/profile dropdown. ``modules`` carries
    the same plugin-contributed account entries the Django header renders from
    ``profile_modules`` (see plugins/core/profile_modules.py), so both roads
    show the same dropdown without a second source of truth.
    """
    user = request.user if request.user.is_authenticated else None
    learning = {"active": 0, "completed": 0, "next": None}
    if user:
        try:
            from plugins.learning.models import Enrollment

            rows = Enrollment.objects.filter(user=user)
            active = rows.filter(status=Enrollment.Status.ACTIVE)
            next_enrollment = active.select_related("course").order_by("-last_accessed_at", "-enrolled_at").first()
            learning = {
                "active": active.count(),
                "completed": rows.filter(status=Enrollment.Status.COMPLETED).count(),
                "next": {
                    "title": next_enrollment.course.title,
                    "href": next_enrollment.course.get_absolute_url(),
                    "progress": next_enrollment.progress,
                } if next_enrollment else None,
            }
        except Exception:
            logger.exception("auth_status learning summary failed")
    try:
        from plugins.core.profile_modules import profile_modules

        modules = profile_modules(request)
    except Exception:
        logger.exception("auth_status profile modules failed")
        modules = []
    display_name = None
    avatar_url = None
    if user:
        try:
            from apps.domain.models import Person

            person = Person.objects.filter(user=user).first()
            if person is not None:
                display_name = (
                    person.full_name
                    or person.email
                    or user.email
                    or None
                )
                avatar = person.profile_image
                if avatar is not None:
                    try:
                        avatar_url = avatar.get_rendition("width-96").url
                    except Exception:
                        avatar_url = None
        except Exception:
            logger.exception("auth_status person lookup failed")

    roles: list[str] = []
    can_manage_courses = False
    if user:
        try:
            from core.permissions import can, user_has_role

            can_manage_courses = can(user, "course.manage")
            if user_has_role(user, "Moderator") or user.is_staff or user.is_superuser:
                roles.append("moderator")
            if user_has_role(user, "Editor") or can_manage_courses:
                roles.append("editor")
            from plugins.learning.models import Course, Enrollment

            if Course.objects.filter(instructor=user).exists():
                roles.append("teacher")
            if Enrollment.objects.filter(user=user).exists():
                roles.append("student")
        except Exception:
            logger.exception("auth_status role summary failed")

    return JsonResponse({
        "authenticated": user is not None,
        "user": {
            "email": user.email,
            "display": display_name,
            "avatar_url": avatar_url,
        } if user else None,
        "learning": learning,
        "modules": modules,
        "roles": roles,
        "can_manage_courses": can_manage_courses,
    })


def social_providers_api(request):
    """GET /apis/auth/social-providers/ — list of configured social providers.

    Only providers that actually have credentials are returned (see
    ``LandingSocialAccountAdapter.list_apps``), so the frontend can render
    social buttons only when they can complete an OAuth round-trip.
    """
    try:
        from allauth.socialaccount.adapter import get_adapter

        adapter = get_adapter(request)
        providers = []
        seen = set()
        for provider in adapter.list_providers(request):
            pid = getattr(provider, "id", None)
            if not pid or pid in seen:
                continue
            seen.add(pid)
            providers.append({"id": pid, "name": getattr(provider, "name", pid)})
        return JsonResponse({"providers": providers})
    except Exception:
        logger.exception("social_providers_api failed")
        return JsonResponse({"providers": []})


def _comment_to_dict(comment) -> dict:
    """Flatten one approved PostComment for the JSON roads."""
    return {
        "id": comment.pk,
        "author": comment.display_name,
        "display": comment.display_name,
        "body": comment.body,
        "created_at": comment.created_at.isoformat() if comment.created_at else "",
    }


def blog_comments_api(request, slug):
    """GET/POST /apis/blog/<slug>/comments/ — the post comment thread.

    GET — the approved comments (public, drives the Astro road and any
    embed). POST — creates a comment; requires an authenticated session.
    Accepts form-encoded (HTMX) or JSON bodies with ``body``. HTMX requests
    get a rendered comment-card fragment back for an instant swap; everyone
    else gets JSON (201 / 400 / 401 / 404).
    """
    from apps.content.models.comments import PostComment
    from apps.pages.models import BlogPostPage

    post = BlogPostPage.objects.filter(slug=slug).first()
    if post is None:
        return JsonResponse({"error": "Post not found"}, status=404)

    if request.method == "POST":
        user = request.user if request.user.is_authenticated else None
        if user is None:
            return JsonResponse(
                {"error": "Authentication required — sign in to comment."},
                status=401,
            )
        import json

        body = ""
        if request.content_type == "application/json":
            try:
                body = json.loads(request.body.decode("utf-8")).get("body", "")
            except (json.JSONDecodeError, UnicodeDecodeError):
                body = ""
        else:
            body = request.POST.get("body", "")
        body = str(body).strip()
        if not body or len(body) > 2000:
            return JsonResponse(
                {"error": "Comments must be between 1 and 2000 characters."},
                status=400,
            )

        comment = PostComment.objects.create(
            post=post, author=user, body=body, is_approved=True
        )
        logger.info("blog_comment: %s on %s (id=%s)", user, post.slug, comment.pk)
        payload = _comment_to_dict(comment)
        if request.headers.get("HX-Request"):
            return render(
                request,
                "content/partials/comment.html",
                {"comment": comment},
            )
        return JsonResponse(payload, status=201)

    comments = [_comment_to_dict(c) for c in post.get_approved_comments()]
    return JsonResponse({"comments": comments, "total": len(comments)})


@csrf_exempt
def htxm_ping_api(request):
    """GET /fragment/ping/ — returns the current server time as an HTML fragment.

    Used by the homepage HTMX demo to show live fragment swapping.
    """
    from datetime import datetime

    from django.http import HttpResponse

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return HttpResponse(
        f'<div class="text-center">'
        f'<p class="font-mono text-2xl font-bold text-op-link tabular-nums">{now}</p>'
        f'<p class="mt-1 font-mono text-[0.65rem] uppercase tracking-[0.16em] text-op-muted">'
        f'server time · text/html fragment</p>'
        f'</div>'
    )


@csrf_exempt
def contact_submit_api(request):
    """POST /fragment/contact/ — handle the contact form submission.

    Accepts form-encoded (Django template form) or JSON (Astro ContactForm)
    bodies with ``name``/``email``/``subject``/``message``. Returns an HTML
    fragment for HTMX swaps into ``#contact-form-result`` (the Django form)
    and JSON for plain API consumers. Every valid submission is persisted as
    a ``ContactSubmission`` snippet (the archived operit-custom-platform / Custom Platforms
    enhancement) so inquiries are reviewable in the Wagtail admin.
    """
    import json
    import re

    from core.abuse import client_ip, contact_rate_limited

    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    data = {}
    if request.method == "POST":
        if request.content_type == "application/json":
            try:
                data = json.loads(request.body.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                data = {}
        else:
            data = request.POST

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    subject = str(data.get("subject", "")).strip()
    topic = str(data.get("topic", "")).strip()
    message = str(data.get("message", "")).strip()
    # Honeypot the public contact forms render invisibly; bots fill it.
    honeypot = str(data.get("website", "") or "")
    sender = client_ip(request)

    errors = []
    if not name:
        errors.append("Please provide your name.")
    if not EMAIL_RE.match(email):
        errors.append("Please provide a valid email address.")
    if len(message) < 10:
        errors.append("Please write a message (at least 10 characters).")

    def fragment(text, ok):
        from django.http import HttpResponse
        klass = "text-op-live font-medium" if ok else "text-red-500 font-medium"
        return HttpResponse(f'<p class="{klass}">{text}</p>')

    def accepted():
        """The one success answer — shared by real and honeypot submissions."""
        from django.utils.html import escape

        if request.headers.get("HX-Request"):
            # User input is interpolated into an HTML fragment — escape it so a
            # crafted name/email cannot inject markup into the swap target.
            return fragment(
                f"✓ Thanks, {escape(name)}! We'll get back to you at {escape(email)} within one business day.",
                True,
            )
        return JsonResponse(
            {"success": True, "message": f"Thanks, {name}! We'll be in touch."}
        )

    if request.method == "POST":
        # Unauthenticated endpoint that emails the admins: cap per client, then
        # let a filled honeypot through to the success path without storing or
        # sending anything.
        if contact_rate_limited(sender):
            logger.warning("contact_submit throttled %s", sender)
            throttled = "Too many messages from this connection. Please try again later."
            if request.headers.get("HX-Request"):
                return fragment(throttled, False)
            return JsonResponse({"success": False, "message": throttled}, status=429)
        if honeypot.strip():
            logger.info("contact_submit honeypot tripped from %s", sender)
            return accepted()

    if errors:
        detail = "<br>".join(errors)
        if request.headers.get("HX-Request"):
            return fragment(detail, False)
        return JsonResponse({"success": False, "message": detail}, status=400)

    logger.info(
        "contact_submit: %s <%s> topic=%s %s",
        name, email, topic or "(none)", subject or "(no subject)",
    )

    # Persist the submission — the audit trail every contact form needs. The
    # model mirrors the archived operit-custom-platform / Custom Platforms ContactSubmission.
    try:
        from apps.content.models.contact import ContactSubmission

        submission = ContactSubmission.objects.create(
            form_id="landing-contact",
            page_id=0,
            page_title="Contact page",
            page_url=request.build_absolute_uri(),
            submitted_data={
                "name": name,
                "email": email,
                "subject": subject,
                "topic": topic,
                "message": message,
            },
            ip_address=None if sender == "unknown" else sender,
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
            referrer=request.META.get("HTTP_REFERER", ""),
        )
        # Notify the site admins in the background. This is deliberately
        # best-effort: a broker outage must never turn a saved inquiry into a
        # 500 for the visitor (the ContactSubmission audit row is the source
        # of truth and can be retried from the worker/admin).
        try:
            from plugins.workers.email_tasks import (
                send_contact_form_notification,
                send_contact_form_notification_now,
            )

            try:
                send_contact_form_notification.send(submission.pk)
            except Exception as exc:
                # Local/dev often has no broker. Do not lose the request
                # notification just because the queue is unavailable; the
                # direct path uses the configured mail backend (console in
                # dev, SMTP in production).
                logger.warning(
                    "contact_submit notification enqueue failed (%s); sending directly",
                    exc,
                )
                send_contact_form_notification_now(submission.pk)
        except Exception:
            logger.exception("contact_submit notification error")
    except Exception:
        logger.exception("contact_submit persistence error")

    return accepted()


# Django's EmailField caps at 254 chars; reject longer input before it reaches
# the database rather than logging a persistence error for every submission.
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_EMAIL_LENGTH = 254


@csrf_exempt
def newsletter_subscribe_api(request):
    """POST /api/newsletter/subscribe/ — subscribe an email address.

    Accepts form-encoded or JSON body with ``email`` (and optional ``source``).
    Upserts a ``NewsletterSubscriber`` row (re-activates if it was paused),
    then returns an HTML fragment (HTMX swap into ``#newsletter-feedback``)
    or JSON.
    """
    # Parse the email + source from the request body. ``website`` is the
    # honeypot the public forms render invisibly; bots fill it, visitors never
    # see it.
    email = ""
    source = "footer"
    honeypot = ""
    if request.method == "POST":
        if request.content_type == "application/json":
            try:
                body = json.loads(request.body.decode("utf-8"))
                email = str(body.get("email", "")).strip()
                source = str(body.get("source", "footer")).strip() or "footer"
                honeypot = str(body.get("website", ""))
            except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
                pass
        else:
            email = request.POST.get("email", "").strip()
            source = request.POST.get("source", "footer").strip() or "footer"
            honeypot = request.POST.get("website", "")

    def _reject(message: str, status: int = 400):
        """Answer a rejected submission in the shape the caller can render.

        HTMX only swaps on a successful response, so a 400 would produce no
        feedback at all: htmx skips the swap and this project's global
        ``htmx:responseError`` listener fires the generic "Something went
        wrong" toast. The fragment *is* the answer to a handled request, so
        HTMX gets it with 200 and states the problem in place; JSON callers
        keep the honest status.
        """
        if request.headers.get("HX-Request"):
            from django.http import HttpResponse
            from django.utils.html import escape

            return HttpResponse(
                '<div class="live-fragment__fallback">'
                f'<p class="text-sm font-medium text-red-500">✗ {escape(message)}</p>'
                '<p class="mt-1 text-xs text-op-muted">Check the address and try again.</p>'
                "</div>"
            )
        return JsonResponse({"success": False, "message": message}, status=status)

    def _accepted(address: str):
        """The one success answer — shared by real and honeypot submissions."""
        # Check if this is an HTMX request — return HTML fragment for swap.
        if request.headers.get("HX-Request"):
            from django.http import HttpResponse
            from django.utils.html import escape
            # User input is interpolated into an HTML fragment — escape it so a
            # crafted email cannot inject markup into the HTMX swap target.
            safe_email = escape(address)
            return HttpResponse(
                '<div class="live-fragment__fallback" style="border-color:hsl(var(--op-live))">'
                '<p class="text-op-live font-medium">✓ Subscribed!</p>'
                '<p class="text-sm text-op-muted mt-1">We\'ll send updates to '
                f'<code class="font-mono text-op-ink">{safe_email}</code>.</p>'
                '</div>'
            )
        return JsonResponse({
            "success": True,
            "message": f"Subscribed! We'll send updates to {address}.",
        })

    if request.method == "POST":
        from core.abuse import client_ip, rate_limited

        sender = client_ip(request)
        # This endpoint is unauthenticated and sends mail, so cap how often one
        # client may use it. HTMX still gets a fragment (via _reject); JSON
        # callers get an honest 429.
        if rate_limited("newsletter-subscribe", sender):
            logger.warning("newsletter_subscribe throttled %s", sender)
            return _reject(
                "Too many signups from this connection. Please try again later.",
                status=429,
            )
        # A filled honeypot never reaches a human: answer exactly like a
        # success so the script records no signal, but store and send nothing.
        if honeypot.strip():
            logger.info("newsletter_subscribe honeypot tripped from %s", sender)
            return _accepted(email)

    if not email:
        return _reject("Please provide an email address.")

    if len(email) > MAX_EMAIL_LENGTH or not EMAIL_RE.match(email):
        return _reject("Please enter a valid email address.")

    # Persist the subscription — upsert by email, re-activate paused rows.
    subscriber = None
    created = False
    try:
        from apps.content.models.newsletter import NewsletterSubscriber

        subscriber, created = NewsletterSubscriber.objects.get_or_create(
            email__iexact=email,
            defaults={"email": email, "source": source, "is_active": True},
        )
        if not created:
            # Normalize the stored address casing + re-activate.
            if subscriber.email != email:
                subscriber.email = email
            subscriber.is_active = True
            subscriber.source = source or subscriber.source
            subscriber.save(update_fields=["email", "is_active", "source", "updated_at"])
        logger.info("newsletter_subscribe: %s (new=%s, source=%s)", email, created, source)
    except Exception:
        logger.exception("newsletter_subscribe persistence error for %s", email)
        return _reject("Could not subscribe right now. Please try again.", status=500)

    # Fire the post-subscribe side effects — a branded welcome email on fresh
    # signups and an idempotent push to the configured email provider — without
    # ever blocking the response (the service logs its own failures).
    if subscriber is not None:
        try:
            from apps.content.services.newsletter import notify_newsletter_subscription
            notify_newsletter_subscription(subscriber, is_new=created)
        except Exception:
            logger.exception("newsletter_subscribe side effects error for %s", email)

    return _accepted(email)


def newsletter_status_api(request):
    """GET /api/newsletter/status/ — subscriber count for the footer badge.

    Returns the number of active subscribers so the UI can show social proof
    (e.g. "Join 1,200+ readers").
    """
    try:
        from apps.content.models.newsletter import NewsletterSubscriber

        count = NewsletterSubscriber.objects.filter(is_active=True).count()
    except Exception:
        count = 0
    return JsonResponse({"subscriber_count": count})


# ── Ecomm cart JSON road (Astro shop island) ────────────────────────────────
# Session/account-scoped cart mutations that mirror the server-rendered
# /components/ecomm/ views: the Astro island posts JSON here, the Django
# road posts forms to the plugin — both mutate the SAME Cart rows.

def _ecomm_json(request) -> dict:
    """Parse a JSON body (empty dict on malformed input)."""
    import json

    if request.content_type != "application/json":
        return {}
    try:
        data = json.loads(request.body.decode("utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def _ecomm_product_or_none(product_id):
    """The published Product snippet by id, or None."""
    from apps.content.models.products import Product

    try:
        return Product.objects.get(pk=int(product_id), is_published=True)
    except (Product.DoesNotExist, TypeError, ValueError):
        return None


def _ecomm_course_or_none(course_id):
    """The published Course snippet by id, or None."""
    from plugins.learning.models import Course

    try:
        return Course.objects.get(pk=int(course_id), is_published=True)
    except (Course.DoesNotExist, TypeError, ValueError):
        return None


def shop_cart_api(request):
    """GET/POST /apis/ecomm/cart/ — the cart state + JSON mutations.

    GET returns the current cart summary (same shape as /apis/shop/). POST
    mutates it: ``{"action": "add"|"set"|"remove", "product_id": id,
    "course_id": id, "quantity": n}`` — ``add`` increments (min 1), ``set``
    overwrites the line quantity, ``remove`` drops the line. Lines can be
    product-backed (``product_id``) or course-backed (``course_id``). Checkout
    is a separate POST to ``/apis/ecomm/checkout/``; every response carries the
    fresh cart state so the island never needs a second round-trip.
    """
    from plugins.ecomm.models import Cart

    if request.method == "POST":
        data = _ecomm_json(request)
        action = str(data.get("action", "add")).lower()
        course = (
            _ecomm_course_or_none(data.get("course_id"))
            if data.get("course_id") is not None
            else None
        )
        product = None if course is not None else _ecomm_product_or_none(data.get("product_id"))
        if course is None and product is None:
            return JsonResponse({"error": "unknown_product"}, status=400)
        try:
            quantity = max(0, int(data.get("quantity", 1)))
        except (TypeError, ValueError):
            quantity = 1
        cart = Cart.for_request(request)
        if course is not None:
            item = cart.items.filter(cart=cart, course=course).first()
        else:
            item = cart.items.filter(cart=cart, product=product).first()
        if action == "remove" or (action == "set" and quantity <= 0):
            if item is not None:
                item.delete()
        elif action == "set":
            if item is None:
                item = cart.items.create(course=course, product=product, quantity=max(1, quantity))
            else:
                item.quantity = max(1, quantity)
                item.save(update_fields=["quantity"])
        else:  # add
            if item is None:
                cart.items.create(course=course, product=product, quantity=max(1, quantity))
            else:
                item.quantity += max(1, quantity)
                item.save(update_fields=["quantity"])
    return JsonResponse({"ok": True, **_ecomm_cart_state(request)})


def shop_checkout_api(request):
    """POST /apis/ecomm/checkout/ — capture, pay, and email the order.

    Mirrors plugins.ecomm.views.checkout for JSON consumers: creates the
    order + items, takes payment (mock by default), clears the cart and sends
    the confirmation mail. An empty cart is a 400 — never a silent success.
    """
    from apps.events.payments import PaymentGatewayError
    from plugins.ecomm.models import Cart
    from plugins.ecomm.services import (
        capture_order_from_cart,
        notify_order_confirmation,
        remember_order,
    )

    if request.method != "POST":
        return JsonResponse({"error": "method_not_allowed"}, status=405)
    cart = Cart.for_request(request)
    if not cart.items.exists():
        return JsonResponse({"error": "empty_cart"}, status=400)
    data = _ecomm_json(request)
    user = getattr(request, "user", None)
    email = str(data.get("email") or getattr(user, "email", "") or "").strip()
    if not email:
        return JsonResponse({"error": "email_required"}, status=400)
    # Same transaction as the HTML checkout road — see plugins.ecomm.services.
    try:
        order = capture_order_from_cart(cart, user=user, email=email)
    except PaymentGatewayError:
        logger.exception("shop_checkout_api payment failed")
        return JsonResponse({"error": "payment_failed"}, status=400)
    if order is None:
        return JsonResponse({"error": "empty_cart"}, status=400)
    remember_order(request, order)
    notify_order_confirmation(order)
    return JsonResponse({
        "ok": True,
        "order": {
            "id": order.pk,
            "status": order.status,
            "total": str(order.total),
            "email": order.email,
            "payment_provider": order.payment_provider,
            "payment_reference": order.payment_reference,
        },
        **_ecomm_cart_state(request),
    })
