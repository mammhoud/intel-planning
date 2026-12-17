"""Fragment contract — one declaration of every HTMX fragment this site serves.

Every page surface has three things that used to be spread across
``apps/handlers/views.py`` (the full-document road) and ``apps/pages/api.py``
(the ``/fragment/pages/<slug>/`` road):

* **options** — how the fragment is swapped (target, swap, push-url,
  indicator, SSE, timeout). Declared per fragment and override-able through
  the ``FUSION_FRAGMENTS`` setting, then enriched per request with the
  django-fusion plugin signals (``HX-Request``, ``HX-Target``,
  ``text/event-stream`` …). See :func:`fragment_options`.
* **args** — what the endpoint needs to resolve a page (the Wagtail ``slug``
  URL kwarg). Declared as ``args`` on each :class:`FragmentSpec`; the
  endpoint template is derived from it so the Astro shell never hard-codes
  fragment URLs.
* **context** — the keys every fragment guarantees, plus the per-page extras
  (phase outcomes, prompt phase, brand boards, shop items …). Built once by
  :func:`build_page_context` and consumed by BOTH roads, so a fragment can
  never drift from the full document it replaces.

The payload published by ``GET /apis/fragments/``
(``apps.pages.api.fragment_contract_api``) and validated by
``manage.py fragment_contract`` are both derived from this module — one
declaration, three consumers (PageHandler, fragment API, frontend/build).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable
from urllib.parse import quote

from django.conf import settings
from django.urls import NoReverseMatch, reverse
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)

#: The stable swap target both shells render.
#:
#: * Astro shell → ``<main id="page-region" data-fusion-target="page-region">``
#: * Django shell → ``<main id="page-region">`` in ``pages/base.html``
#:
#: The fragment response still wraps its content in ``#page-content`` (the
#: long-standing fragment identifier asserted by the page tests); `#page-region`
#: is the *region it is swapped into*, so the two ids never collide.
FRAGMENT_TARGET_ID = "page-region"
FRAGMENT_TARGET = f"#{FRAGMENT_TARGET_ID}"

#: Fragment endpoint template — ``page_fragment_api`` resolves by slug.
FRAGMENT_ENDPOINT_TEMPLATE = "/fragment/pages/{slug}/"

#: Default swap options, mirrored by the frontend (``src/lib/htmx-nav.ts``).
#: Override any key through ``settings.FUSION_FRAGMENTS["options"]``.
DEFAULT_FRAGMENT_OPTIONS: dict[str, Any] = {
    "target": FRAGMENT_TARGET,
    "swap": "innerHTML",
    "push_url": True,
    "history": True,
    "indicator": None,
    "scroll": "top",
    "sse": True,
    "timeout_ms": 15000,
}

#: Context keys every fragment/document guarantees regardless of page type.
BASE_CONTEXT_KEYS: tuple[str, ...] = (
    "page",
    "content",
    "localized_content",
    "localized_blocks",
    "localized_body",
    "content_language",
    "breadcrumb_current",
    "breadcrumbs",
    "about_subnav_current",
    "show_stack_strip",
    "nav_items",
    "site_name",
    "fusion_render_first",
    "fusion_render_mode",
    "fusion_fragment",
)


@dataclass(frozen=True, slots=True)
class FragmentSpec:
    """Declarative description of one page fragment.

    Attributes:
        name: Stable contract key (``home``, ``product``, …).
        model: Wagtail page class name the spec applies to.
        slug: Default slug used to build the endpoint when the page has no
            editor-controlled slug (index pages are pinned by the seed).
        args: URL arguments the endpoint consumes — ``("slug",)`` for detail
            pages, empty for singleton/index pages.
        template: Full-document template (the non-HTMX road).
        fragment: Dotted fragment identifier (the HTMX road).
        context_extra: Extra context keys this page contributes on top of
            :data:`BASE_CONTEXT_KEYS`.
        options: Per-fragment option overrides merged over the defaults.
    """

    name: str
    model: str
    slug: str
    args: tuple[str, ...] = ()
    route: str = ""
    template: str = ""
    fragment: str = "pages.fragments.page"
    context_extra: tuple[str, ...] = ()
    context_overrides: dict[str, Any] = field(default_factory=dict)
    options: dict[str, Any] = field(default_factory=dict)

    @property
    def detail(self) -> bool:
        """True when the endpoint takes the page slug from the route."""
        return "slug" in self.args

    def endpoint_for(self, slug: str | None = None) -> str:
        """Build the fragment URL for *slug* (defaults to the spec slug)."""
        try:
            return reverse("page_fragment_api", kwargs={"slug": slug or self.slug})
        except NoReverseMatch:  # pragma: no cover - urlconf not mounted (tests)
            return FRAGMENT_ENDPOINT_TEMPLATE.format(slug=quote(slug or self.slug))

    def to_dict(self) -> dict[str, Any]:
        """Serializable payload for ``GET /apis/fragments/`` and the command."""
        return {
            "name": self.name,
            "model": self.model,
            "slug": self.slug,
            "route": self.route,
            "endpoint": FRAGMENT_ENDPOINT_TEMPLATE,
            "endpoint_for": self.endpoint_for(self.slug),
            "args": list(self.args),
            "template": self.template,
            "fragment": self.fragment,
            "context": [*BASE_CONTEXT_KEYS, *self.context_extra],
        }


#: The page fragments this site serves, in menu order. ``args=("slug",)``
#: marks detail pages (their endpoint is ``/fragment/pages/<page-slug>/``);
#: everything else is a singleton/index page pinned by its seeded slug.
FRAGMENTS: tuple[FragmentSpec, ...] = (
    FragmentSpec("home", "HomePage", "home", route="/", template="pages/home.html"),
    FragmentSpec("about", "AboutPage", "about", route="/about/", template="pages/about.html",
                 context_extra=("about_subnav_current",)),
    FragmentSpec("about_team", "TeamPage", "team", route="/about/team/",
                 template="pages/team.html", context_extra=("about_subnav_current",)),
    FragmentSpec("about_startup", "StartupPage", "startup", route="/about/startup/",
                 template="pages/startup.html", context_extra=("about_subnav_current",)),
    FragmentSpec("about_founder", "FounderPage", "founder", route="/about/founder/",
                 template="pages/founder.html", context_extra=("about_subnav_current",)),
    # Services is the canonical tree — it moved out of About, so there is no
    # longer a second view over this page: ``/services/`` IS the consolidated
    # delivery document and ``/about/services/`` is a permanent redirect to it.
    FragmentSpec("services", "ServicesPage", "services", route="/services/",
                 template="pages/services.html", context_extra=("phases",),
                 context_overrides={
                     "breadcrumbs": [
                         {"label": "Home", "href": "/"},
                         {"label": "Services", "href": "/services/"},
                     ],
                 }),
    FragmentSpec("pricing", "PricingPage", "pricing", route="/pricing/", template="pages/pricing.html"),
    FragmentSpec("blog", "BlogPage", "blog", route="/blog/", template="pages/blog.html"),
    FragmentSpec("blog_post", "BlogPostPage", "blog-post", args=("slug",),
                 route="/blog/{slug}/", template="pages/blog_post.html"),
    FragmentSpec("products", "ProductsPage", "products", route="/products/",
                 template="pages/products.html",
                 context_extra=("product_cards", "show_stack_strip")),
    FragmentSpec("product", "ProductPage", "product", args=("slug",),
                 route="/products/{slug}/", template="pages/product.html",
                 context_extra=("product_cards", "show_stack_strip")),
    FragmentSpec("brand", "BrandPage", "brand", route="/brand/", template="pages/brand.html",
                 fragment="pages.fragments.brand",
                 context_extra=("brand_boards", "display_mode")),
    FragmentSpec("features", "FeaturesPage", "features", route="/services/benefits/",
                 template="pages/features.html"),
    FragmentSpec("contact", "ContactPage", "contact", route="/contact/", template="pages/contact.html"),
    FragmentSpec("faq", "FaqPage", "faq", route="/faq/", template="pages/faq.html"),
    FragmentSpec("privacy", "PrivacyPage", "privacy", route="/privacy/", template="pages/privacy.html"),
    FragmentSpec("shop", "ShopPage", "shop", route="/shop/", template="pages/shop.html",
                 context_extra=("shop_items",)),
    # Delivery documents in the Services tree — they render in place at
    # /services/phases/* and their fragment endpoints stay resolvable so old
    # HTMX targets never 404.
    FragmentSpec("phase", "PhasePage", "phase", args=("slug",),
                 route="/services/phases/{slug}/", template="pages/phase.html",
                 context_extra=("phase_outcomes", "phase_prompts")),
    FragmentSpec("prompt", "PromptPage", "prompt", args=("slug", "prompt_slug"),
                 route="/services/phases/{slug}/prompts/{prompt_slug}/",
                 template="pages/prompt.html",
                 context_extra=("phase", "localized_phase")),
)

_BY_MODEL: dict[str, FragmentSpec] = {}
for _spec in FRAGMENTS:
    # Canonical spec per model — an alternate (synthetic-model) spec never
    # shadows the page model it decorates.
    _BY_MODEL.setdefault(_spec.model, _spec)
_BY_NAME: dict[str, FragmentSpec] = {spec.name: spec for spec in FRAGMENTS}
_BY_SLUG: dict[str, FragmentSpec] = {spec.slug: spec for spec in FRAGMENTS}
_BY_ROUTE: dict[str, FragmentSpec] = {spec.route: spec for spec in FRAGMENTS if spec.route}


def spec_for_name(name: str | None) -> FragmentSpec | None:
    """Resolve a spec by its contract name (``?fragment=services_benefits``)."""
    if not name:
        return None
    return _BY_NAME.get(str(name).strip())


def spec_for_route(path: str | None) -> FragmentSpec | None:
    """Resolve a spec from a public path (``/services/phases/<slug>/``)."""
    if not path:
        return None
    normalized = "/" + str(path).strip("/")
    if normalized != "/":
        normalized += "/"
    return _BY_ROUTE.get(normalized)


def spec_for(page_or_model: Any) -> FragmentSpec | None:
    """Resolve the spec for a page instance or model class name."""
    model = (
        page_or_model
        if isinstance(page_or_model, str)
        else getattr(page_or_model, "__class__", None).__name__
    )
    return _BY_MODEL.get(model)


def spec_for_slug(slug: str) -> FragmentSpec | None:
    """Resolve a spec from a public slug (falls back to a detail spec)."""
    normalized = str(slug or "").strip("/") or "home"
    spec = _BY_SLUG.get(normalized)
    if spec is not None:
        return spec
    # A detail page (product/blog post) — the endpoint is the same shape.
    for candidate in FRAGMENTS:
        if candidate.detail:
            return FragmentSpec(
                name=candidate.name,
                model=candidate.model,
                slug=normalized,
                args=candidate.args,
                template=candidate.template,
                fragment=candidate.fragment,
                context_extra=candidate.context_extra,
            )
    return None


def endpoint_for_slug(slug: str) -> str:
    """Public fragment URL for a page slug — never raises."""
    spec = spec_for_slug(slug)
    try:
        return reverse("page_fragment_api", kwargs={"slug": str(slug).strip("/") or "home"})
    except NoReverseMatch:  # pragma: no cover - urlconf not mounted (tests)
        if spec is not None:
            return spec.endpoint_for(slug)
        return FRAGMENT_ENDPOINT_TEMPLATE.format(slug=quote(str(slug)))


# ── Options ─────────────────────────────────────────────────────────────────


def configured_options() -> dict[str, Any]:
    """Default options merged with ``settings.FUSION_FRAGMENTS['options']``."""
    options = dict(DEFAULT_FRAGMENT_OPTIONS)
    configured = getattr(settings, "FUSION_FRAGMENTS", None) or {}
    if isinstance(configured, dict):
        overrides = configured.get("options")
        if isinstance(overrides, dict):
            options.update({key: value for key, value in overrides.items() if value is not None})
    return options


def _plugin_signals(request) -> dict[str, Any]:
    """Request-side django-fusion plugin detection (best effort).

    Wraps ``django_fusion.plugins.plugins.detect(request)`` — the shared
    registry the product plugins publish into (``core/registry.py``) — so a
    fragment response can report which plugin features the request used
    without every view teaching itself the header contract.
    """
    if request is None:
        return {"signals": [], "plugins": []}
    try:
        from django_fusion.plugins import plugins as plugin_registry

        detected = plugin_registry.detect(request)
    except Exception:  # pragma: no cover - older django-fusion / defensive
        logger.debug("fusion plugin detection unavailable", exc_info=True)
        return {"signals": [], "plugins": []}
    return {
        "signals": list(detected.get("signals", [])),
        "plugins": list(detected.get("recommended", [])),
    }


def fragment_options(request=None, spec: FragmentSpec | None = None) -> dict[str, Any]:
    """Resolve the swap options for one fragment request.

    Precedence: defaults → ``settings.FUSION_FRAGMENTS`` → per-spec overrides
    → request signals (SSE advertisement, plugin detection). The result is the
    ``fusion_fragment`` context key both roads read and the payload published
    at ``/apis/fragments/``.
    """
    options = configured_options()
    if spec is not None and spec.options:
        options.update(spec.options)
    options["name"] = spec.name if spec is not None else ""
    options["history"] = bool(options.get("push_url", True) and options.get("history", True))

    detected = _plugin_signals(request)
    options["signals"] = detected["signals"]
    options["plugins"] = detected["plugins"]
    if request is not None:
        accept = request.META.get("HTTP_ACCEPT", "") if hasattr(request, "META") else ""
        options["transport"] = "sse" if "text/event-stream" in accept else "html"
    else:
        options["transport"] = "html"
    return options


# ── Context ─────────────────────────────────────────────────────────────────


def site_name() -> str:
    """The display name every fragment/document renders (one source)."""
    return str(
        getattr(settings, "FUSION_SITE_NAME", None)
        or getattr(settings, "WAGTAIL_SITE_NAME", None)
        or "Custom Platforms"
    )


def _get_translation(page, language: str):
    """Resolve the requested translation, falling back explicitly to English."""
    from apps.content.models.translations import PageTranslation

    translation = PageTranslation.for_page(page, language)
    if translation is None and language != "en":
        translation = PageTranslation.for_page(page, "en")
    return translation


def localized_title(page, language: str) -> str:
    """Return the translated title used by HTML headings and breadcrumbs."""
    translation = _get_translation(page, language)
    if translation and translation.title:
        return translation.title
    return page.title


def localized_body(page, language: str) -> str:
    """Return translated body text without trusting editor-supplied HTML."""
    translation = _get_translation(page, language)
    if translation and translation.body:
        return strip_tags(translation.body)
    return ""


def localized_blocks(page, language: str) -> dict[str, list]:
    """Bind translated section headings onto the canonical Wagtail blocks."""
    from apps.pages.api import _deep_merge, _stream_to_plain

    translation = _get_translation(page, language)
    overrides = translation.content if translation and isinstance(translation.content, dict) else {}
    localized = {
        field_name: []
        for field_name in (
            "cta", "stats", "features", "services", "process", "tech",
            "team", "blog", "pricing", "faq", "testimonials", "contact",
            "outcomes",
        )
    }
    for field_name in localized:
        stream = getattr(page, field_name, None)
        if not stream:
            continue
        field_override = overrides.get(field_name)
        bound = []
        for index, child in enumerate(stream):
            if isinstance(field_override, dict) and index == 0:
                # Merge onto a plain tree that keeps Page instances, then
                # re-hydrate through to_python so nested StructBlocks render
                # as real bound values instead of raw dict reprs.
                base_value = _stream_to_plain(child.value, keep_pages=True)
                merged_value = _deep_merge(base_value, field_override)
                bound.append(child.block.bind(child.block.to_python(merged_value)))
            else:
                bound.append(child)
        localized[field_name] = bound
    return localized


def about_subnav_current(page) -> str:
    """Return the active About-section link, or an empty value elsewhere."""
    return {
        "AboutPage": "about",
        "TeamPage": "team",
        "StartupPage": "startup",
        "FounderPage": "founder",
    }.get(getattr(page, "__class__", None).__name__, "")


def breadcrumbs(page, language: str) -> list[dict]:
    """The in-page trail for subpages — localized when an overlay exists."""

    def label_for(target, fallback):
        return localized_title(target, language) if target else fallback

    page_name = getattr(page, "__class__", None).__name__
    if page_name in ("TeamPage", "FounderPage", "StartupPage"):
        about = page.get_parent().specific
        return [
            {"label": label_for(about.get_parent().specific, "Home"), "href": "/"},
            {"label": label_for(about, "About"), "href": "/about/"},
        ]
    if page_name == "PhasePage":
        services = page.get_parent().specific
        home = services.get_parent().specific
        return [
            {"label": label_for(home, "Home"), "href": "/"},
            {"label": label_for(services, "Services"), "href": "/services/"},
        ]
    if page_name == "PromptPage":
        phase = page.get_parent().specific
        services = phase.get_parent().specific
        home = services.get_parent().specific
        return [
            {"label": label_for(home, "Home"), "href": "/"},
            {"label": label_for(services, "Services"), "href": "/services/"},
            {"label": label_for(phase, phase.title), "href": f"/services/phases/{phase.slug}/"},
        ]
    if page_name == "ProductPage":
        products = page.get_parent().specific
        home = products.get_parent().specific
        return [
            {"label": label_for(home, "Home"), "href": "/"},
            {"label": label_for(products, "Awards"), "href": "/products/"},
        ]
    if page_name == "BlogPostPage":
        blog = page.get_parent().specific
        home = blog.get_parent().specific
        return [
            {"label": label_for(home, "Home"), "href": "/"},
            {"label": label_for(blog, "Blog"), "href": "/blog/"},
        ]
    return []


def _phase_extras(request, page, context: dict) -> dict:
    """Delivery-phase fragment extras: outcomes + linked prompts."""
    from apps.pages.api import _apply_page_translation, _page_to_dict
    from apps.pages.models import PromptPage

    localized = context.get("localized_content", {})
    outcomes = localized.get("outcomes")
    if not isinstance(outcomes, list):
        outcomes = [line.strip() for line in page.outcomes.splitlines() if line.strip()]
    language = context.get("content_language", "en")
    return {
        "phase_outcomes": outcomes,
        "phase_prompts": [
            {
                "title": _apply_page_translation(prompt, _page_to_dict(prompt), language).get(
                    "title", prompt.title
                ),
                "slug": prompt.slug,
                "href": f"/services/phases/{page.slug}/prompts/{prompt.slug}/",
            }
            for prompt in PromptPage.objects.live().child_of(page).order_by("title")
        ],
    }


def _prompt_extras(request, page, context: dict) -> dict:
    """Implementation-prompt extras: the parent phase, localized."""
    from apps.pages.api import _apply_page_translation, _page_to_dict

    phase = page.get_parent().specific
    return {
        "phase": phase,
        "localized_phase": _apply_page_translation(
            phase, _page_to_dict(phase), context.get("content_language", "en")
        ),
    }


def _brand_extras(request, page, context: dict) -> dict:
    """Brand-kit extras: editorial palette overrides + surfacing mode."""
    from apps.pages.brand_spec import get_brand_boards

    brand_page = page if getattr(page, "__class__", None).__name__ == "BrandPage" else None
    return {
        "brand_boards": get_brand_boards(brand_page=brand_page),
        "display_mode": getattr(page, "display_mode", "both"),
    }


def _shop_extras(request, page, context: dict) -> dict:
    """Storefront extras: the catalog cards ship with the first response."""
    getter = getattr(page, "get_shop_items", None)
    return {"shop_items": getter() if callable(getter) else []}


#: Per-model context contributors. Each returns only its own extras, so the
#: shared keys stay defined once in :func:`build_page_context`.
PAGE_EXTRAS: dict[str, Callable[[Any, Any, dict], dict]] = {
    "PhasePage": _phase_extras,
    "PromptPage": _prompt_extras,
    "BrandPage": _brand_extras,
    "ShopPage": _shop_extras,
}


def apply_page_extras(request, page, context: dict) -> dict:
    """Merge the per-page contributor for *page* into *context* (in place)."""
    contributor = PAGE_EXTRAS.get(getattr(page, "__class__", None).__name__)
    if contributor is None:
        return context
    try:
        context.update(contributor(request, page, context))
    except Exception:  # pragma: no cover - defensive; extras are best effort
        logger.exception("fragment extras failed for %s", getattr(page, "slug", page))
    return context


def build_page_context(
    request, page, *, spec: FragmentSpec | None = None, extra: dict | None = None
) -> dict:
    """THE canonical page context — both the full document and the fragment.

    Called by ``apps.handlers.views.LandingPageView.get_context_data`` and by
    ``apps.pages.api.page_fragment_api`` (and the SSE fragment streamer), so
    the two roads can never drift: same localization, same navigation, same
    breadcrumbs, same fragment options.

    Pass *spec* to render an alternate view over the same page — e.g.
    ``?fragment=services_benefits`` renders the benefits document from the
    ServicesPage's sibling FeaturesPage.
    """
    from apps.pages.api import (
        _apply_page_translation,
        _page_to_dict,
        _requested_content_language,
        get_effective_render_first,
    )

    spec = spec or spec_for(page)
    content_language = _requested_content_language(request) if request is not None else "en"
    serialized = _apply_page_translation(page, _page_to_dict(page), content_language)
    render_first = get_effective_render_first(request) if request is not None else False

    context: dict[str, Any] = {
        "page": page,
        "content": page,
        "localized_content": serialized,
        "localized_blocks": localized_blocks(page, content_language),
        "localized_body": localized_body(page, content_language),
        "content_language": content_language,
        "breadcrumb_current": localized_title(page, content_language),
        "breadcrumbs": breadcrumbs(page, content_language),
        # About-section subpage nav (team / startup / founder) — the shared
        # about_subnav partial renders right after the hero; empty for every
        # other page so the shared content region renders nothing. Services is
        # no longer part of this section (it owns the /services/ tree).
        "about_subnav_current": about_subnav_current(page),
        # Product-road stack strip (catalog + detail) — view-computed so the
        # template never evaluates get_product_cards twice on the catalog page.
        "show_stack_strip": getattr(page, "__class__", None).__name__
        in ("ProductsPage", "ProductPage"),
        # Main nav (show_in_nav items only) — the single nav builder so the
        # header partial, the API and the fragment road share one contract.
        "nav_items": _nav_items(request),
        "site_name": site_name(),
        # django-fusion settings config — which content-delivery option this
        # request is served under (FUSION_RENDER_FIRST / X-Fusion-Render-First).
        "fusion_render_first": render_first,
        "fusion_render_mode": "fusion-render" if render_first else "data-api",
        # Fragment options/args for this page (the contract both roads read).
        "fusion_fragment": fragment_options(request, spec),
        "fusion_fragment_spec": spec,
        "fusion_fragment_endpoint": spec.endpoint_for(getattr(page, "slug", spec.slug))
        if spec
        else "",
    }
    apply_page_extras(request, page, context)
    if spec is not None and spec.context_overrides:
        context.update(spec.context_overrides)
    if extra:
        context.update(extra)
    return context


def _nav_items(request) -> list[dict]:
    """Navigation via the ONE builder in ``core.site`` (never a second copy)."""
    try:
        from core.site import get_nav_items

        return get_nav_items(request)
    except Exception:  # pragma: no cover - navigation must never break rendering
        logger.exception("navigation build failed")
        return []


# ── Contract payload ────────────────────────────────────────────────────────


def contract_payload() -> dict[str, Any]:
    """The serializable fragment contract published to the frontend.

    ``GET /apis/fragments/`` and ``manage.py fragment_contract`` both return
    this exact payload: swap options, the endpoint template, and one entry per
    page fragment with its args + guaranteed context keys.
    """
    routes: dict[str, Any] = {}
    for spec in FRAGMENTS:
        if not spec.route or "{" in spec.route:
            continue
        endpoint = spec.endpoint_for(spec.slug)
        routes[spec.route] = {
            "name": spec.name,
            "endpoint": endpoint,
            "push_url": spec.route,
            "args": list(spec.args),
        }
    return {
        "version": 1,
        "source": "django-fusion",
        "target": FRAGMENT_TARGET_ID,
        "endpoint": FRAGMENT_ENDPOINT_TEMPLATE,
        "options": configured_options(),
        "base_context": list(BASE_CONTEXT_KEYS),
        "routes": routes,
        "fragments": [spec.to_dict() for spec in FRAGMENTS],
    }


def contract_problems() -> list[str]:
    """Report contract drift (missing templates / duplicate names / args).

    Templates are resolved through Django's template loaders, so app-level
    template directories are honoured exactly as at render time.
    """
    from django.template import TemplateDoesNotExist
    from django.template.loader import get_template

    problems: list[str] = []
    seen: set[str] = set()
    for spec in FRAGMENTS:
        if spec.name in seen:
            problems.append(f"duplicate fragment name {spec.name!r}")
        seen.add(spec.name)
        if not spec.route:
            problems.append(f"{spec.name}: no public route declared")
        for template in (spec.template, spec.fragment.replace(".", "/") + ".html"):
            if not template:
                continue
            try:
                get_template(template)
            except TemplateDoesNotExist:
                problems.append(f"{spec.name}: template {template!r} does not resolve")
        if spec.detail and not spec.args:
            problems.append(f"{spec.name}: detail fragment must declare args")
    return problems


__all__ = [
    "BASE_CONTEXT_KEYS",
    "DEFAULT_FRAGMENT_OPTIONS",
    "FRAGMENTS",
    "FRAGMENT_ENDPOINT_TEMPLATE",
    "FRAGMENT_TARGET",
    "FRAGMENT_TARGET_ID",
    "FragmentSpec",
    "PAGE_EXTRAS",
    "about_subnav_current",
    "apply_page_extras",
    "breadcrumbs",
    "build_page_context",
    "configured_options",
    "contract_payload",
    "contract_problems",
    "endpoint_for_slug",
    "fragment_options",
    "localized_blocks",
    "localized_body",
    "localized_title",
    "site_name",
    "spec_for",
    "spec_for_name",
    "spec_for_route",
    "spec_for_slug",
]
