"""Template context processors — the language catalog for every template.

Exposes the seeded ``SiteLanguage`` snippet (or a static mirror before the
first ``seed_pages`` run) so templates never hardcode language codes, native
names, flags, or directions. Direction derives from the catalog's ``dir``
field — the same source the switcher and the ``/apis/content/languages/``
endpoint consume — instead of literal ``dir="rtl"`` guards.

The JSON variants are plain strings: ``{{ fusion_languages_json }}`` renders
autoescaped inside an ``x-data`` attribute (entities decode back to real
quotes), while ``{{ fusion_language_dirs_json|safe }}`` is for raw ``<script>``
content where HTML entities would be a JS syntax error.
"""

from __future__ import annotations

import json

# Static mirror of DEFAULT_SITE_LANGUAGES so every template still renders
# before ``seed_pages`` runs (fresh DB / first boot).
_FALLBACK_LANGUAGES = [
    {"code": "en", "native": "English", "flag": "🇬🇧", "dir": "ltr"},
    {"code": "ar", "native": "العربية", "flag": "🇸🇦", "dir": "rtl"},
    {"code": "sv", "native": "Svenska", "flag": "🇸🇪", "dir": "ltr"},
    {"code": "fr", "native": "Français", "flag": "🇫🇷", "dir": "ltr"},
    {"code": "de", "native": "Deutsch", "flag": "🇩🇪", "dir": "ltr"},
    {"code": "es", "native": "Español", "flag": "🇪🇸", "dir": "ltr"},
    {"code": "pt", "native": "Português", "flag": "🇧🇷", "dir": "ltr"},
]


def _site_languages() -> list[dict]:
    try:
        from .models.languages import SiteLanguage

        rows = list(SiteLanguage.active().order_by("sort_order", "code"))
        if rows:
            return [row.as_dict() for row in rows]
    except Exception:
        pass
    return [dict(item) for item in _FALLBACK_LANGUAGES]


def fusion_languages(request):
    """Attach the language catalog + direction map to the template context."""
    languages = _site_languages()
    return {
        "fusion_languages": languages,
        "fusion_languages_json": json.dumps(languages, ensure_ascii=False),
        "fusion_language_dirs_json": json.dumps(
            {item["code"]: item["dir"] for item in languages},
            ensure_ascii=False,
        ),
    }


# ── Navigation (header + footer) ────────────────────────────────────────────
# Static mirror of the footer groups hardcoded in pages/partials/footer.html
# so an unseeded SiteSettings keeps the exact shipped footer.
_DEFAULT_FOOTER_GROUPS: list[dict] = [
    {
        "title": "Platform",
        "links": [
            {"label": "Benefits", "href": "/services/benefits/"},
            {"label": "Services", "href": "/services/"},
            {"label": "Tools", "href": "/products/"},
            {"label": "Webinars", "href": "/webinars/"},
            {"label": "Awards", "href": "/award-nights/"},
            {"label": "Pricing", "href": "/pricing/"},
            {"label": "Brand", "href": "/brand/"},
            {"label": "About", "href": "/about/"},
        ],
    },
    {
        "title": "Resources",
        "links": [
            {"label": "Articles", "href": "/blog/"},
            {"label": "FAQ", "href": "/faq/"},
            {"label": "Privacy Policy", "href": "/privacy/"},
            {"label": "Contact", "href": "/contact/"},
        ],
    },
    {
        "title": "Community",
        "links": [
            {"label": "Get Started", "href": "/contact/"},
            {"label": "GitHub", "href": "https://github.com/mammhoud"},
            {"label": "LinkedIn", "href": "https://linkedin.com/in/mammhoud"},
            {"label": "Portfolio", "href": "https://mammhoud.github.io"},
        ],
    },
]


def footer_groups(request) -> list[dict]:
    """Footer columns from the Wagtail-managed SiteSettings (fallback: static).

    The Astro road already reads these through ``/apis/site/settings/``; this
    gives the Django-rendered footer the identical, editor-managed source.
    """
    try:
        from .models.settings import SiteSettings

        instance = SiteSettings.objects.first()
        if instance is not None:
            groups: list[dict] = []
            for group in instance.footer_link_groups.all().order_by("sort_order"):
                links = [
                    {"label": link.label, "href": link.url}
                    for link in group.links.all().order_by("sort_order")
                ]
                if links:
                    groups.append({"title": group.title, "links": links})
            if groups:
                return groups
    except Exception:
        pass
    return [dict(group, links=[dict(link) for link in group["links"]]) for group in _DEFAULT_FOOTER_GROUPS]


def _footer_settings() -> dict:
    """Footer copy from SiteSettings, shared by the Django footer partial.

    The Astro footer reads the same fields through /apis/site/settings/. Empty
    values fall through to the defaults in the template.
    """
    fields = (
        "footer_description",
        "footer_copyright",
        "footer_text_secondary",
        "newsletter_prompt",
    )
    settings = {field: "" for field in fields}
    try:
        from .models.settings import SiteSettings

        instance = SiteSettings.objects.first()
        if instance is not None:
            settings.update(
                {field: getattr(instance, field, "") or "" for field in fields}
            )
    except Exception:
        pass
    return settings


def navigation(request):
    """Ship ``nav_items`` + ``footer_groups`` to EVERY rendered template.

    View-provided context still wins (Django view context overrides context
    processors), so the page handlers' translated ``nav_items`` keep priority;
    pages that never set it (auth, tasks, error pages, plain views) no longer
    render an empty header nav. Both values degrade to ``[]`` — a context
    processor must never break a render.
    """
    try:
        from core.site import get_nav_items

        nav_items = get_nav_items(request)
    except Exception:
        nav_items = []
    try:
        groups = footer_groups(request)
    except Exception:
        groups = []
    try:
        from plugins.core.profile_modules import profile_modules

        modules = profile_modules(request)
    except Exception:
        modules = []
    return {
        "nav_items": nav_items,
        "footer_groups": groups,
        "footer_settings": _footer_settings(),
        "profile_modules": modules,
    }
