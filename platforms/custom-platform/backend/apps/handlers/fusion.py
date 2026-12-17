"""
Custom Platforms Landing routing — django-fusion Application for the marketing pages.

The public marketing surface is registered as a single ``Application`` with
one ``menu_path`` entry per page (name / icon / title metadata), reusing the
existing ``PageHandler`` subclasses so the enhanced dual-mode pipeline stays
intact:

* plain browser load   → full document (``strategy == "full"``)
* HTMX request         → content-region fragment (``strategy == "fragment"``)

The Application adds the fusion-routing layer on top: namespaced routes,
``application_context()`` shared site data, and ``menu_items()`` menu
integration (every ``menu_path`` pattern becomes a menu item with its icon +
title). ``apps/handlers/urls.py`` remains the flat fallback reference; this
module is the canonical registry consumed by the root URL conf.
"""
from __future__ import annotations

from django.urls import path
from django.views.generic import RedirectView
from django_fusion.routes.core.base import menu_path
from django_fusion.routes.core.sites import Application

from apps.domain.site.views import ProfileTabView
from apps.domain.site.views.profile import EnrollmentControlView
from apps.domain.site.views.public_profile import PublicProfileCardView
from apps.handlers import views
from apps.pages.api import get_effective_render_first


class LandingPagesApplication(Application):
    """Marketing pages — every public route, declared once with menu metadata.

    Mounted at the site root (``path("", landing_pages_application.url_pattern)``)
    with namespace ``pages``. The ``PageHandler`` subclasses below keep the
    fragment/full dual-mode renderer; the menu metadata feeds django-fusion's
    ``menu_items()`` and any side-nav renderer.
    """

    title = "Pages"
    icon = "web"
    app_name = "pages"

    urlpatterns = [
        menu_path("", views.LandingHomeView.as_view(), name="home", icon="home", title="Home"),
        menu_path("about/", views.AboutPageView.as_view(), name="about", icon="info", title="About"),
        menu_path("about/team/", views.TeamPageView.as_view(), name="about_team", icon="group", title="Team"),
        menu_path("about/startup/", views.StartupPageView.as_view(), name="about_startup", icon="rocket_launch", title="Startup"),
        menu_path("about/founder/", views.FounderPageView.as_view(), name="about_founder", icon="person", title="Founder"),
        # Services moved out of About — /services/ is now the canonical tree and
        # the legacy About URL redirects permanently. Registered as a plain
        # ``path`` (not ``menu_path``) so it contributes NO About menu item.
        path("about/services/", RedirectView.as_view(url="/services/", permanent=True), name="about_services"),
        # Company merged into About — legacy URL redirects permanently.
        path("company/", RedirectView.as_view(url="/about/", permanent=True), name="company_redirect"),
        # Projects merged into Products — the catalog carries the repo project
        # grid; the legacy URL redirects permanently.
        path("projects/", RedirectView.as_view(url="/products/", permanent=True), name="projects_redirect"),
        menu_path("services/", views.ServicesPageView.as_view(), name="services", icon="construction", title="Services"),
        menu_path("services/benefits/", views.FeaturesPageView.as_view(), name="services_benefits", icon="tune", title="Benefits"),
        # Service detail documents — seeded root-level FeaturesPages. Plain paths
        # (no extra nav items) that resolve the page by slug and render the full
        # section stack instead of falling through to Wagtail's generic serve().
        # /courses/ is the public workshop catalog — a root FeaturesPage that
        # needs the fragment/section-stack handler, not Wagtail's generic serve.
        menu_path("courses/", views.ServiceDetailPageView.as_view(page_slug="courses"), name="courses", icon="school", title="Courses"),
        path("conferences/", views.ServiceDetailPageView.as_view(page_slug="conferences"), name="service_conferences"),
        path("webinars/", views.ServiceDetailPageView.as_view(page_slug="webinars"), name="service_webinars"),
        path("award-nights/", views.ServiceDetailPageView.as_view(page_slug="award-nights"), name="service_award_nights"),
        path("software-engineering/", RedirectView.as_view(url="/services/", permanent=True), name="retired_software_engineering"),
        path("ai-agents/", RedirectView.as_view(url="/services/", permanent=True), name="retired_ai_agents"),
        path("cloud-engineering/", RedirectView.as_view(url="/services/", permanent=True), name="retired_cloud_engineering"),
        path("cost-optimization/", RedirectView.as_view(url="/services/", permanent=True), name="retired_cost_optimization"),
        path("monitoring/", RedirectView.as_view(url="/services/", permanent=True), name="retired_monitoring"),
        # Delivery phases + prompts are real pages in the Services tree — they
        # render in place instead of bouncing to a consolidated document.
        path("services/phases/<slug:slug>/prompts/<slug:prompt_slug>/", views.PromptPageView.as_view(), name="service_prompt"),
        path("services/phases/<slug:slug>/", views.PhasePageView.as_view(), name="service_phase"),
        # ── Account profile — one tabbed surface, one URL space ──────────
        # Registered as plain ``path``s (not ``menu_path``): the profile is an
        # authenticated account surface reached from the header account
        # dropdown, so it must not contribute a marketing-header menu item.
        # ``/profile/`` is the landing; every tab is also a real URL so it
        # works without JavaScript and HTMX can push the same URL.
        path("profile/", ProfileTabView.as_view(), name="profile"),
        path("profile/settings/", ProfileTabView.as_view(), name="profile_settings"),
        path(
            "profile/settings/<slug:tab>/",
            ProfileTabView.as_view(),
            name="profile_settings_tab",
        ),
        # Subscription controls from the profile's learning table — pause and
        # resume post back into #profile-panel as HTML, the same panel the
        # click came from.
        path(
            "profile/settings/learning/enrollment/<int:pk>/<str:status>/",
            EnrollmentControlView.as_view(),
            name="profile_enrollment_control",
        ),
        # ── Public member card — one URL, two roads ──────────────────
        # The public half of the profile: the card renders as a document, or
        # as the card-only fragment over HTMX (same URL, HX-Request), with the
        # Cache-Control the member's visibility tier requires.
        path(
            "people/<str:username>/",
            PublicProfileCardView.as_view(),
            name="public_profile_card",
        ),
        menu_path("pricing/", views.PricingPageView.as_view(), name="pricing", icon="payments", title="Pricing"),
        menu_path("blog/", views.BlogPageView.as_view(), name="blog", icon="edit_note", title="Blog"),
        path("blog/<slug:slug>/", views.BlogPostPageView.as_view(), name="blog_post"),
        menu_path("products/", views.ProductsPageView.as_view(), name="products", icon="inventory_2", title="Awards"),
        # Formint was previously published as Forge POS. Keep old external
        # links useful while the canonical slug remains formint-pos.
        path("products/forge-pos/", RedirectView.as_view(url="/products/", permanent=True), name="forge_pos_redirect"),
        path("products/<slug:slug>/", views.ProductPageView.as_view(), name="product"),
        path("products/<slug:slug>/preview/<slug:edition>/", views.ProductPreviewView.as_view(), name="product_preview"),
        menu_path("shop/", views.ShopPageView.as_view(), name="shop", icon="shopping_bag", title="Shop"),
        menu_path("brand/", views.BrandPageView.as_view(), name="brand", icon="palette", title="Brand"),
        # Benefits moved under Services — legacy URL redirects permanently.
        path("features/", RedirectView.as_view(url="/services/benefits/", permanent=True), name="features_redirect"),
        menu_path("contact/", views.ContactPageView.as_view(), name="contact", icon="mail", title="Contact"),
        menu_path("faq/", views.FaqPageView.as_view(), name="faq", icon="help", title="FAQ"),
        menu_path("privacy/", views.PrivacyPageView.as_view(), name="privacy", icon="policy", title="Privacy"),
    ]

    def application_context(self, request) -> dict:
        """Shared site data for routed views and the fusion menu system.

        Mirrors the context the ``PageHandler`` views attach themselves, so a
        routed child view (or any renderer consuming ``application_context``)
        gets the same site name, navigation, and render-mode contract.
        """
        from core.site import landing_module

        render_first = get_effective_render_first(request)
        return {
            "site_name": "Custom Platforms",
            "nav_items": landing_module.get_navigation_context(request),
            "fusion_render_first": render_first,
            "fusion_render_mode": "fusion-render" if render_first else "data-api",
        }


# Singleton — mounted once from the root URL conf.
landing_pages_application = LandingPagesApplication()
