"""
Landing fragment endpoints.

These routes sit *before* Wagtail's catch-all so HTMX requests (and plain
loads) are served by the django-fusion ``PageHandler`` pipeline instead of
Wagtail's built-in ``serve()`` — giving us the unified fragment/layout
renderer described in ``apps/handlers/views.py``.
"""
from django.urls import path
from django.views.generic import RedirectView

from apps.handlers import views

urlpatterns = [
    path("", views.LandingHomeView.as_view(), name="home"),
    path("about/", views.AboutPageView.as_view(), name="about"),
    path("about/team/", views.TeamPageView.as_view(), name="about_team"),
    path("about/startup/", views.StartupPageView.as_view(), name="about_startup"),
    path("about/founder/", views.FounderPageView.as_view(), name="about_founder"),
    # Services moved out of About — /services/ is canonical; the legacy About
    # path redirects permanently (kept named ``about_services`` so any existing
    # ``{% url %}`` / ``reverse()`` call site keeps resolving).
    path("about/services/", RedirectView.as_view(url="/services/", permanent=True), name="about_services"),
    # Company merged into About — legacy URL redirects permanently.
    path("company/", RedirectView.as_view(url="/about/", permanent=True), name="company_redirect"),
    # Projects merged into Products — the catalog carries the repo project
    # grid; the legacy URL redirects permanently.
    path("projects/", RedirectView.as_view(url="/products/", permanent=True), name="projects_redirect"),
    path("services/", views.ServicesPageView.as_view(), name="services"),
    path("services/benefits/", views.FeaturesPageView.as_view(), name="services_benefits"),
    path("services/phases/<slug:slug>/prompts/<slug:prompt_slug>/", views.PromptPageView.as_view(), name="service_prompt"),
    path("services/phases/<slug:slug>/", views.PhasePageView.as_view(), name="service_phase"),
    # Service detail documents (seeded FeaturesPages). Explicit routes so each
    # one renders its own section stack instead of falling to Wagtail's serve().
    path("conferences/", views.ServiceDetailPageView.as_view(page_slug="conferences"), name="service_conferences"),
    path("webinars/", views.ServiceDetailPageView.as_view(page_slug="webinars"), name="service_webinars"),
    path("award-nights/", views.ServiceDetailPageView.as_view(page_slug="award-nights"), name="service_award_nights"),
    path("software-engineering/", RedirectView.as_view(url="/services/", permanent=True), name="retired_software_engineering"),
    path("ai-agents/", RedirectView.as_view(url="/services/", permanent=True), name="retired_ai_agents"),
    path("cloud-engineering/", RedirectView.as_view(url="/services/", permanent=True), name="retired_cloud_engineering"),
    path("cost-optimization/", RedirectView.as_view(url="/services/", permanent=True), name="retired_cost_optimization"),
    path("monitoring/", RedirectView.as_view(url="/services/", permanent=True), name="retired_monitoring"),
    path("pricing/", views.PricingPageView.as_view(), name="pricing"),
    path("blog/", views.BlogPageView.as_view(), name="blog"),
    path("blog/<slug:slug>/", views.BlogPostPageView.as_view(), name="blog_post"),
    path("products/", views.ProductsPageView.as_view(), name="products"),
    path("products/<slug:slug>/", views.ProductPageView.as_view(), name="product"),
    path("products/<slug:slug>/preview/<slug:edition>/", views.ProductPreviewView.as_view(), name="product_preview"),
    path("brand/", views.BrandPageView.as_view(), name="brand"),
    path("features/", RedirectView.as_view(url="/services/benefits/", permanent=True), name="features_redirect"),
    path("contact/", views.ContactPageView.as_view(), name="contact"),
    path("faq/", views.FaqPageView.as_view(), name="faq"),
    path("privacy/", views.PrivacyPageView.as_view(), name="privacy"),
    # Shop — storefront over the ecomm plugin (catalog grid + cart link).
    path("shop/", views.ShopPageView.as_view(), name="shop"),
]
