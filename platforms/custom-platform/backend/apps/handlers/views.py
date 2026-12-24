"""
Landing page handlers — django-fusion views wired into Wagtail.

Why these exist
---------------
Wagtail normally serves each page through its own ``serve()``. By routing the
public landing URLs through ``PageHandler`` subclasses instead (see
``apps/handlers/urls.py`` — these sit *before* Wagtail's catch-all), every
request goes through django-fusion's unified render pipeline
(``FragmentHandlerMixin``):

    1. ``setup()`` — ``resolve_strategy()`` detects the request strategy:
       ``"fragment"`` (HTMX ``HX-Request`` header, or UnPoly) or ``"full"``
       (plain browser load).
    2. ``get_context_data()`` — loads the Wagtail page instance (via the
       tree, not the DB directly) + its StreamField content blocks.
    3. ``render_response()`` — the single render entry point:

       * ``strategy == "fragment"``  →  ``pages/fragments/page.html``
         (just the content region, swapped in by HTMX)
       * ``strategy == "full"``      →  the page's own template
         (``pages/home.html``, ``pages/about.html``, …) — a full document.

       The *same* Django templates the Astro frontend mirrors render as
       server-side HTML in both cases.

Mechanism (backend → HTML → HTMX/Alpine)
----------------------------------------
- Plain request  → full document (server-rendered HTML, header + footer).
- HTMX request   → fragment — just the content region, so the Astro/Alpine
  shell swaps it into the page without a full navigation.
- Alpine.js hydrates micro-interactions (accordion, toggle, count-up)
  declared as ``x-*`` attributes in those templates.

Skeleton loading
----------------
Both paths ship a default skeleton: the full-page templates include
``partials/skeleton.html`` (shown while the browser waits for first paint)
and HTMX requests show the ``htmx-indicator`` overlay while the fragment is
in flight. See ``partials/skeleton.html`` for the mechanism.

Why each view has a hard-coded ``template_name``
------------------------------------------------
``resolve_template_name()`` uses ``fragment_name`` (fragment strategy) or
``template_name`` (full strategy) — there is no Wagtail-derived fallback, so
each subclass pins the page template explicitly. This also keeps the
handlers independent of Wagtail's model→template mapping, mirroring the
Astro frontend's route→page map.
"""
from __future__ import annotations

import json

from django.http import Http404, HttpRequest
from django_fusion.routes.pages.handler import PageHandler

from apps.handlers.fragments import (
    about_subnav_current,
    breadcrumbs,
    build_page_context,
    localized_blocks,
    localized_body,
    localized_title,
)
from apps.pages.api import (
    _apply_page_translation,
    _page_to_dict,
    contact_payload,
)
from apps.pages.models import (
    AboutPage,
    BlogPage,
    BlogPostPage,
    BrandPage,
    ContactPage,
    FaqPage,
    FeaturesPage,
    FounderPage,
    HomePage,
    PhasePage,
    PricingPage,
    PrivacyPage,
    ProductPage,
    ProductsPage,
    PromptPage,
    ServicesPage,
    ShopPage,
    StartupPage,
    TeamPage,
)

# The dotted fragment identifier → template ``pages/fragments/page.html``.
# Rendered for HTMX requests; the same content the Astro shell swaps in.
FRAGMENT_NAME = "pages.fragments.page"


class LandingPageView(PageHandler):
    """
    Base handler — renders a Wagtail landing page through the django-fusion
    fragment/layout pipeline.

    Subclass per page type with a ``template_name`` and ``_get_page()``.

    NOTE: do NOT override ``render_to_response`` here. django-fusion's
    ``_render_fragment_response`` / ``_render_layout_response`` already call
    ``render_to_response``; overriding it to call ``render_response`` again
    would recurse infinitely. ``ComponentViews.render_to_response`` (the
    base) adds the HTMX headers (``HX-Reswap`` / ``HX-Retarget``) instead.
    """

    model = HomePage  # concrete fallback for the tree lookup below
    template_name = "pages/base.html"  # overridden per subclass
    fragment_name = FRAGMENT_NAME

    def get_context_data(self, request: HttpRequest | None = None, **kwargs) -> dict:
        """Attach the Wagtail page instance + fusion render context.

        The whole page context (localization, navigation, breadcrumbs,
        fragment options/args) is assembled by the shared fragment contract
        (``apps.handlers.fragments.build_page_context``) — the exact same
        builder the ``/fragment/pages/<slug>/`` endpoint uses, so the full
        document and its HTMX fragment can never drift apart.
        """
        context = super().get_context_data(request=request, **kwargs)
        page = self._get_page()
        if page is None:
            # Empty page tree (fresh/unseeded install): every ``_get_page()``
            # strategy degrades to ``None`` here. 404 cleanly — handing None to
            # build_page_context crashes _page_to_dict, and django-fusion's
            # _handle_error re-invokes get_context_data, so the error path
            # would crash identically. Same convention as the slug-based
            # handlers below (unknown slug → Http404).
            raise Http404(
                f"No page to render at {self.request.path!r} — the Wagtail page tree is empty"
            )
        context.update(build_page_context(self.request, page))
        return context

    # ── Thin delegations (one implementation: apps.handlers.fragments) ──
    # Kept as methods so existing callers/tests that reach through a handler
    # instance keep working; the logic itself lives in the contract module.

    def _get_localized_title(self, page, language: str) -> str:
        """Return the translated title used by HTML headings and breadcrumbs."""
        return localized_title(page, language)

    def _get_localized_body(self, page, language: str) -> str:
        """Return translated body text without trusting editor-supplied HTML."""
        return localized_body(page, language)

    def _get_localized_blocks(self, page, language: str) -> dict[str, list]:
        """Bind translated section headings onto the canonical Wagtail blocks."""
        return localized_blocks(page, language)

    def _get_about_subnav_current(self, page) -> str:
        """Return the active About-section link, or an empty value elsewhere."""
        return about_subnav_current(page)

    def _get_breadcrumbs(self, page) -> list[dict]:
        """The in-page trail for subpages — localized when an overlay exists."""
        language = self.context.get("content_language") if hasattr(self, "context") else None
        if language is None:
            from apps.pages.api import _requested_content_language

            language = _requested_content_language(self.request)
        return breadcrumbs(page, language)

    def _get_nav_items(self) -> list[dict]:
        """Return the main navigation items (delegates to core.site)."""
        from core.site import get_nav_items

        return get_nav_items(self.request)

    def _get_page(self) -> HomePage:
        """Resolve the page instance from the request path via the Wagtail tree."""
        path = self.request.path.strip("/") or "home"
        from wagtail.models import Page

        page = Page.objects.filter(url_path=f"/{path}/").first()
        if page is None:
            return self.model.objects.first()  # fallback: home
        return page.specific


# ── Per-page handlers (one class per Wagtail model) ─────────────────
# Each mirrors the Astro frontend route: `/` home, `/about`, `/services`,
# `/products` (+ `/products/<slug>/` product pages), `/contact`, `/faq`,
# `/privacy`.

class LandingHomeView(LandingPageView):
    """Home page — full document or ``#main`` fragment for HTMX."""

    template_name = "pages/home.html"

    def _get_page(self) -> HomePage:
        return HomePage.objects.first()


class AboutPageView(LandingPageView):
    template_name = "pages/about.html"

    def _get_page(self) -> AboutPage:
        return AboutPage.objects.first()


class ServicesPageView(LandingPageView):
    template_name = "pages/services.html"

    def _get_page(self) -> ServicesPage:
        return ServicesPage.objects.first()


class PricingPageView(LandingPageView):
    template_name = "pages/pricing.html"

    def _get_page(self) -> PricingPage:
        return PricingPage.objects.first()


class BlogPageView(LandingPageView):
    template_name = "pages/blog.html"

    def _get_page(self) -> BlogPage:
        return BlogPage.objects.first()


class BlogPostPageView(LandingPageView):
    """A single blog post — resolved by slug from the Blog index children.

    Post pages are children of the Blog page, so they are looked up from the
    ``<slug>`` URL kwarg (their full url_path is ``/blog/<slug>/``). Unknown
    slugs are a 404 — never a silent fallback to another post.
    """

    model = BlogPostPage
    template_name = "pages/blog_post.html"

    def _get_page(self) -> BlogPostPage:
        """Resolve the post page by slug — unknown slugs are 404, never a fallback."""
        slug = self.kwargs.get("slug")
        page = BlogPostPage.objects.filter(slug=slug).first() if slug else None
        if page is None:
            raise Http404(f"No blog post with slug {slug!r}")
        return page


class ProductsPageView(LandingPageView):
    template_name = "pages/products.html"

    def _get_page(self) -> ProductsPage:
        return ProductsPage.objects.first()


class ProductPageView(LandingPageView):
    """A single product page — resolved by slug from the Products page children.

    Product pages are children of the Products page, so they are looked up
    from the ``<slug>`` URL kwarg rather than the generic url_path resolver
    (their full url_path is ``/home/products/<slug>/``).
    """

    model = ProductPage
    template_name = "pages/product.html"

    def _get_page(self) -> ProductPage:
        """Resolve the product page by slug — unknown slugs are 404, never a fallback."""
        slug = self.kwargs.get("slug")
        page = ProductPage.objects.filter(slug=slug).first() if slug else None
        if page is None:
            raise Http404(f"No product page with slug {slug!r}")
        return page


class ProductPreviewView(LandingPageView):
    """Per-edition preview page — /products/<slug>/preview/<edition>/.

    A flexible subpage that previews ONE edition of a product (e.g. the
    Operit POS Community terminal, the vResume resume mock, the Loop site
    builder). Renders the product lockup, the edition's price/tagline/
    features, and a stylized product mock keyed by product slug. Unknown
    slugs or edition names are 404s.
    """

    model = ProductPage
    template_name = "pages/product_preview.html"

    def _get_page(self) -> ProductPage:
        """Resolve the product page by slug — unknown slugs are 404."""
        slug = self.kwargs.get("slug")
        page = ProductPage.objects.filter(slug=slug).first() if slug else None
        if page is None:
            raise Http404(f"No product page with slug {slug!r}")
        return page

    def get_context_data(self, request: HttpRequest | None = None, **kwargs) -> dict:
        context = super().get_context_data(request=request, **kwargs)
        page = context.get("page") or self._get_page()
        edition_name = self.kwargs.get("edition", "")
        edition = page.get_edition(edition_name)
        if edition is None:
            raise Http404(f"No edition named {edition_name!r} on {page.slug}")
        # Other editions of the same product — links for switching previews.
        context["preview_edition"] = edition
        from django.utils.text import slugify

        context["preview_slug"] = slugify(edition_name)
        context["preview_others"] = [
            {"name": e.get("name", ""), "slug": slugify(str(e.get("name", "")))}
            for e in page.get_editions()
            if slugify(str(e.get("name", ""))) != slugify(edition_name)
        ]
        # Preview trail: Home → Products → <product> → <edition> (the edition
        # name is rendered as the current crumb via breadcrumb_current).
        context["breadcrumbs"] = [
            *context.get("breadcrumbs", []),
            {
                "label": context.get("localized_content", {}).get("title", page.title),
                "href": f"/products/{page.slug}/",
            },
        ]
        context["breadcrumb_current"] = edition.get("name", edition_name)
        return context


class BrandPageView(LandingPageView):
    """Brand kit page — the product family's identity system.

    Renders ``pages/brand.html``: one identity board per live product
    (lockup, construction, essence, colour system, voice), driven by
    ``get_brand_boards()`` (BRAND_SPEC + the seeded product cards). The page
    is a real Wagtail model (``BrandPage``) whose ``display_mode`` field
    decides page / modal / both surfacing.
    """

    model = BrandPage
    template_name = "pages/brand.html"
    fragment_name = "pages.fragments.brand"

    def _get_page(self) -> BrandPage:
        """Resolve the brand page — fall back to the products page tree root."""
        page = BrandPage.objects.first()
        return page or ProductsPage.objects.first()

    # ``brand_boards`` / ``display_mode`` come from the fragment contract's
    # BrandPage contributor (apps.handlers.fragments._brand_extras), so the
    # brand fragment and the full document render identical boards.


class TeamPageView(LandingPageView):
    """About → Team subpage (/about/team/) — the people behind the products."""

    template_name = "pages/team.html"

    def _get_page(self) -> TeamPage:
        return TeamPage.objects.first()


class StartupPageView(LandingPageView):
    """About → Startup subpage (/about/startup/) — the custom-platform origin story.

    A real Wagtail page (``StartupPage``, child of About) carrying hero, story
    body, a numbered timeline (process) and stats — mirroring the Astro
    startup page. Falls back to the About page only if the page is missing.
    """

    template_name = "pages/startup.html"

    def _get_page(self) -> StartupPage:
        return StartupPage.objects.first() or AboutPage.objects.first() or HomePage.objects.first()


class FounderPageView(LandingPageView):
    """About → Founder subpage (/about/founder/) — the engineer behind the code.

    A real Wagtail page (``FounderPage``, child of About) carrying hero, story
    body, tech stack and skills grid — mirroring the Astro founder page.
    Falls back to the About page only if the page is missing.
    """

    template_name = "pages/founder.html"

    def _get_page(self) -> FounderPage:
        return FounderPage.objects.first() or AboutPage.objects.first() or HomePage.objects.first()


class PhasePageView(LandingPageView):
    """A service delivery phase, resolved beneath Services by slug."""

    model = PhasePage
    template_name = "pages/phase.html"

    def _get_page(self) -> PhasePage:
        slug = self.kwargs.get("slug")
        page = PhasePage.objects.filter(slug=slug).first() if slug else None
        if page is None or page.get_parent().specific.__class__.__name__ != "ServicesPage":
            raise Http404(f"No phase named {slug!r}")
        return page

    # ``phase_outcomes`` / ``phase_prompts`` come from the fragment contract's
    # PhasePage contributor (apps.handlers.fragments._phase_extras).


class PromptPageView(LandingPageView):
    """A reusable implementation prompt beneath a delivery phase."""

    model = PromptPage
    template_name = "pages/prompt.html"

    def _get_page(self) -> PromptPage:
        slug = self.kwargs.get("prompt_slug")
        page = PromptPage.objects.filter(slug=slug).first() if slug else None
        if page is None:
            raise Http404(f"No prompt named {slug!r}")
        phase_slug = self.kwargs.get("slug")
        parent = page.get_parent().specific
        if parent.__class__.__name__ != "PhasePage" or parent.slug != phase_slug:
            raise Http404(f"No prompt named {slug!r} under phase {phase_slug!r}")
        return page

    # ``phase`` / ``localized_phase`` come from the fragment contract's
    # PromptPage contributor (apps.handlers.fragments._prompt_extras).


class FeaturesPageView(LandingPageView):
    template_name = "pages/features.html"

    def _get_page(self) -> FeaturesPage:
        # Slug lookup, not .first(): several FeaturesPages now exist
        # (service detail documents seeded alongside the benefits page).
        return FeaturesPage.objects.get(slug="features")


class ServiceDetailPageView(LandingPageView):
    """Service detail documents — /conferences/, /webinars/, /award-nights/.

    Each is a root-level ``FeaturesPage`` seeded by ``seed_pages``. The slug
    comes from the URL so one handler covers every service line; without this
    route the pages fall through to Wagtail's generic ``serve()``, which renders
    the hero but never builds the section stack (cards + body).
    """

    template_name = "pages/features.html"
    # The event service line this route serves; set per route via
    # ``as_view(page_slug=...)``. A ``slug`` URL kwarg would still win.
    page_slug = ""

    def get_context_data(self, request=None, **kwargs) -> dict:
        context = super().get_context_data(request=request, **kwargs)
        if self.page_slug == "webinars":
            # The library grid is backend-owned; the same rows the Astro
            # /webinars/ page reads from /api/courses/. (/courses/ retired in
            # W1 — the slug check moved with the page, not with the API.)
            from plugins.learning.models import Course

            context["course_catalog"] = list(
                Course.objects.filter(is_published=True).order_by(
                    "-is_featured", "-created_at"
                )[:100]
            )
        return context

    def _get_page(self) -> FeaturesPage:
        slug = self.kwargs.get("slug") or self.page_slug
        page = FeaturesPage.objects.live().filter(slug=slug).first() if slug else None
        if page is None:
            # A retired service URL: raise 404 so Wagtail's redirect middleware
            # can answer with the seeded permanent redirect instead of a 500.
            from django.http import Http404

            raise Http404("service page not found")
        return page


class ContactPageView(LandingPageView):
    template_name = "pages/contact.html"

    def _get_page(self) -> ContactPage:
        return ContactPage.objects.first()

    def get_context_data(self, request=None, **kwargs) -> dict:
        context = super().get_context_data(request=request, **kwargs)
        contact_data = contact_payload(self._get_page())
        # The assessment CTA uses a stable machine value, so keep it first in
        # the select even when editors only maintain human-readable topics.
        topics = list(
            dict.fromkeys(
                ["infrastructure-and-ai-assessment", *contact_data.get("topics", [])]
            )
        )
        context["contact_data"] = contact_data
        context["contact_topics"] = topics
        context["contact_topics_json"] = json.dumps(topics)
        return context


class FaqPageView(LandingPageView):
    template_name = "pages/faq.html"

    def _get_page(self) -> FaqPage:
        return FaqPage.objects.first()


class PrivacyPageView(LandingPageView):
    template_name = "pages/privacy.html"

    def _get_page(self) -> PrivacyPage:
        return PrivacyPage.objects.first()


class ShopPageView(LandingPageView):
    """Storefront — the ShopPage editorial shell + the ecomm catalog grid.

    ``shop_items`` (the Product snippet cards) ships in the context so the
    template never needs a second round-trip, and the HTMX fragment road
    renders the identical grid from the same context.
    """

    template_name = "pages/shop.html"

    def _get_page(self) -> ShopPage:
        return ShopPage.objects.first()

    # ``shop_items`` (the Product snippet cards) comes from the fragment
    # contract's ShopPage contributor (apps.handlers.fragments._shop_extras),
    # so the template never needs a second round-trip on either road.


# ── Error pages — Fusion HTML (works without JavaScript) ─────────────────


class Error404View(PageHandler):
    """404 Not Found — server-rendered Fusion HTML."""

    template_name = "errors/404.html"
    fragment_name = "errors.404"

    def get_context_data(self, request=None, **kwargs):
        context = super().get_context_data(request=request, **kwargs)
        context["path"] = self.request.path
        return context


class Error500View(PageHandler):
    """500 Server Error — server-rendered Fusion HTML."""

    template_name = "errors/500.html"
    fragment_name = "errors.500"

    def get_context_data(self, request=None, **kwargs):
        return super().get_context_data(request=request, **kwargs)


# ── fusion.doctor() diagnostic endpoint (dev/staging only) ──
from django.http import JsonResponse
from django_fusion.core.doctor import Doctor


def doctor_view(request):
    """Run fusion.doctor() diagnostics and return JSON report."""
    return JsonResponse(Doctor().report().to_dict())
