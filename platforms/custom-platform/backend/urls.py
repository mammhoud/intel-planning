"""Custom Platforms Landing URL configuration — Wagtail admin + document URLs + page routes."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path
from django.views.generic import RedirectView, TemplateView
from django_fusion.core.middlewares.language import set_language_api
from django_fusion.contrib.api import health, branding, layouts
from django_fusion.designer import urls as fusion_designer_urls
from django_fusion.tasks.views import TaskCenterView
from graphene_django.views import GraphQLView
from plugins.learning import views as learning_views
from apps.pages import redirects as pages_redirects
from plugins.learning.api import courses as courses_api
from plugins.learning.site import learning_application
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.documents import urls as wagtaildocs_urls

from apps.content.views import BroadcastEmailView
from apps.handlers.fusion import landing_pages_application
from apps.handlers import inertia_views
from apps.handlers.views import doctor_view
from apps.pages import api as pages_api
from apps.pages.views import InviteAcceptView

# ── Product plugins — aggregated django-fusion Module ──────────────────────
# core.catalogue.build_module() mounts the four plugin Applications
# (learning, ecomm, blog, portfolio) at /components/<plugin>/… . Built lazily
# and guarded: one broken plugin must not take the whole URLconf down
# (plugins_check is the command that fails loudly instead).
try:
    from core.catalogue import components_urlpattern as _build_plugins_module

    _plugins_urlpattern = _build_plugins_module()
except Exception:  # pragma: no cover - defensive; degraded site ≠ dead site
    import logging

    logging.getLogger(__name__).exception("plugin module failed to build")
    _plugins_urlpattern = None

# ── Fusion introspection (plugin map + component usage + render tracker) ──
try:
    from django_fusion.plugins.debug_tools.introspection import (
        fusion_introspection_urls,
    )
except ImportError:  # pragma: no cover - older django-fusion
    fusion_introspection_urls = None

urlpatterns = [
    # Keep the public no-slash admin probes live without enabling global
    # APPEND_SLASH (headless auth POSTs must not be redirected).
    path("django-admin", RedirectView.as_view(url="/django-admin/", permanent=False)),
    path("admin", RedirectView.as_view(url="/admin/", permanent=False)),
    path("django-admin/", admin.site.urls),
    path("fusion/mcp/designer/", include(fusion_designer_urls)),
    # Newsletter broadcast — staff-only, registered BEFORE the wagtail admin
    # include so the fixed path wins. Linked from the NewsletterSubscriber
    # snippet index header button ("Email subscribers").
    path(
        "admin/newsletter/broadcast/",
        BroadcastEmailView.as_view(),
        name="wagtailadmin_newsletter_broadcast",
    ),
    path("admin/", include(wagtailadmin_urls)),
    path("documents/", include(wagtaildocs_urls)),
    # Browsers commonly probe the legacy ICO path even when the document
    # advertises the shared SVG favicon. Keep that probe quiet on both roads.
    path("favicon.ico", RedirectView.as_view(url="/static/favicon.svg", permanent=False)),

    # ── Auth — django-allauth headless API (/api/auth/login, session, …)
    # Consumed by the Alpine login modal (both render roads). Social provider
    # redirects: /api/auth/provider/login?provider=github …
    path("api/auth/", include("allauth.headless.urls")),

    # ── Learning — django-fusion Application (dual-mode HTMX surface) ──
    # The catalogue root is retired: /learning/ permanently redirects to the
    # webinar library at /webinars/ so no platform catalogue URL survives.
    # Subpaths (course detail, enrollment, dashboard, profile) keep resolving
    # below.
    path("learning/", RedirectView.as_view(url="/webinars/", permanent=True), name="learning_redirect"),

    # ── Courses → Webinars (W1 rename) ───────────────────────────────────
    # /courses/ was the learning catalogue; the public library now lives at
    # /webinars/ (Wagtail page + catalog grid). Both the root and every detail
    # URL 301 so existing links, bookmarks and sitemaps keep working. The
    # catalogue API stays at /api/courses/ — no data or client churn.
    path("courses/", pages_redirects.courses_redirect, name="courses_redirect"),
    path("courses/<slug:slug>/", pages_redirects.courses_redirect, name="course_detail_redirect"),
    # ── Events — retired route, mirrored on this road ─────────────────────
    # The Astro road answers /events/ with a 301 to the webinar library
    # (frontend/src/pages/events/index.astro). The events calendar was replaced
    # by the webinar library and the service ladder, so an inbound link must
    # land on the same destination on BOTH roads instead of a Django 404.
    path(
        "events/",
        RedirectView.as_view(url="/webinars/", permanent=True),
        name="events_redirect",
    ),
    # Mounts LearningApplication at /learning/ with the ``learning``
    # namespace (the same namespace plugins.learning.urls exposed, so
    # reverse("learning:course") and {% url 'learning:...' %} keep resolving).
    # Authenticated mutations use the same allauth session cookie as the
    # Astro header/profile.
    path(
        "learning/",
        # Mount the Application's declared patterns with the ``learning``
        # namespace (same namespace plugins.learning.urls exposed, so
        # reverse("learning:course") keeps resolving).
        include((learning_application.urlpatterns, "learning"), namespace="learning"),
    ),

    # ── Chat — course/workspace inbox, thread and HTMX messaging ──────
    path("chat/", include("apps.chat.urls")),

    # ── Webinars — public catalog detail route ─────────────────────────────
    # The Astro webinar dossier lives at /webinars/<slug>/; mount the same
    # canonical Course view there so the Django road serves the identical URL
    # (the Wagtail /webinars/ page handles the root and renders the catalog).
    path(
        "webinars/<slug:slug>/",
        learning_views.course_detail,
        name="webinar_detail_canonical",
    ),

    # ── Auth — server-rendered allauth pages (/accounts/login/, signup,
    #    password reset, email management, email confirmation…). Mirrors the
    #    headless API flows with full pages for no-JS + management screens.
    path("accounts/", include("allauth.urls")),

    # ── Invitation landing — /invite/<token>/ (links built by
    #    InvitationService). Valid tokens are consumed and the recipient is
    #    redirected to allauth signup with the email pre-filled; expired or
    #    unknown tokens render the token_error page.
    path("invite/<str:token>/", InviteAcceptView.as_view(), name="invite_accept"),

    # ── APIs — backend-driven content for the Astro frontend ──────────
    path("i18n/setlang/", set_language_api, name="set_language"),
    path("i18n/", include("django.conf.urls.i18n")),
    # ── Events — public calendar + ticketing/registration JSON API ──
    # Merged from the Evidara events module: the Astro /events/ pages read
    # these endpoints at build time and live at runtime.
    path("apis/events/", include("plugins.events.urls")),
    path("apis/render-mode/", pages_api.render_mode_api, name="render_mode_api"),
    path("apis/site/settings/", pages_api.site_settings_api, name="site_settings_api"),
    path("apis/navigation/", pages_api.navigation_api, name="navigation_api"),
    path("apis/content/languages/", pages_api.content_languages_api, name="content_languages_api"),
    path("apis/contact/", pages_api.contact_api, name="contact_api"),
    path("apis/pricing/", pages_api.pricing_api, name="pricing_api"),
    path("apis/products/", pages_api.products_api, name="products_api"),
    path("apis/courses/", pages_api.courses_api, name="courses_api"),
    path("apis/plugins/", pages_api.plugins_api, name="plugins_api"),

    # ── LMS catalog API — merged LMS frontend course pages (/api/courses/*)
    # Served from the same Course model with the paginated LMS contract
    # (fetchCourseList / fetchCourseDetail in the Astro frontend).
    path("api/courses/", courses_api.list_courses, name="api_courses_list"),
    path("api/courses/filters/", courses_api.course_filters, name="api_courses_filters"),
    path("api/courses/<slug:slug>/", courses_api.course_detail, name="api_courses_detail"),
    # ── Health / Branding / Layouts API (django-fusion contrib) ──
    path("apis/health/", health, name="health_api"),
    path("apis/branding/", branding, name="branding_api"),
    path("apis/layouts/", layouts, name="layouts_api"),
    path("apis/brand/", pages_api.brand_api, name="brand_api"),
    # ── fusion.doctor() diagnostic (dev/staging only) ──
    path("apis/doctor/", doctor_view, name="doctor_api"),
    # ── Shop (ecomm plugin storefront — JSON road for the Astro island) ──
    path("apis/shop/", pages_api.shop_api, name="shop_api"),
    path("apis/ecomm/cart/", pages_api.shop_cart_api, name="shop_cart_api"),
    path("apis/ecomm/checkout/", pages_api.shop_checkout_api, name="shop_checkout_api"),
    path("apis/pages/", pages_api.page_list_api, name="page_list_api"),
    path("apis/pages/<slug:slug>/", pages_api.page_data_api, name="page_data_api"),
    path("apis/blog/<slug:slug>/comments/", pages_api.blog_comments_api, name="blog_comments"),
    # ── Fragment contract — options + args + context keys per page fragment ──
    # Consumed by the Astro shell (HTMX navigation attributes) and validated
    # by `manage.py fragment_contract`. See apps/handlers/fragments.py.
    path("apis/fragments/", pages_api.fragment_contract_api, name="fragment_contract_api"),
    path("fragment/pages/<slug:slug>/", pages_api.page_fragment_api, name="page_fragment_api"),
    path("apis/assets/", pages_api.assets_api, name="assets_api"),

    # ── GraphQL — read-only public API (graphene-django) ──
    # graphiql enabled in DEBUG for the interactive explorer; production
    # serves POST-only JSON. No mutations exposed yet (P3b provisioning).
    path(
        "graphql/",
        GraphQLView.as_view(graphiql=settings.DEBUG),
        name="graphql",
    ),
    # ── Auth status (allauth pages are registered once above) ─────────
    path("apis/auth/status/", pages_api.auth_status_api, name="auth_status_api"),
    path("apis/auth/social-providers/", pages_api.social_providers_api, name="social_providers_api"),

    # ── Task Center — authenticated background-job history ────────────
    path(
        "tasks/",
        TaskCenterView.as_view(site_name="structa-main", template_name="tasks/task_center.html"),
        name="tasks",
    ),

    # ── Fragment endpoints (HTMX HTML swaps) ──────────────────────────
    path("fragment/contact/", pages_api.contact_submit_api, name="contact_submit"),
    path("api/newsletter/subscribe/", pages_api.newsletter_subscribe_api, name="newsletter_subscribe"),
    path("api/newsletter/status/", pages_api.newsletter_status_api, name="newsletter_status"),
    path("fragment/ping/", pages_api.htxm_ping_api, name="htmx_ping"),

]

# ── Product plugins (aggregated django-fusion Module) ─────────────────────────────
# /components/blog/…  /components/ecomm/…  /components/portfolio/…
# /components/learning/… (in addition to the root /learning/ mount).
if _plugins_urlpattern is not None:
    urlpatterns += [_plugins_urlpattern]

urlpatterns += [

    # Landing page handlers — django-fusion LandingPagesApplication: the same
    # PageHandler views rendered through the unified fragment/layout pipeline
    # (HTMX-aware), now registered with menu metadata (name/icon/title). It
    # sits BEFORE Wagtail's catch-all so fragments serve the same templates.
    path(
        "",
        # LandingPagesApplication — the PageHandler routes with menu metadata,
        # mounted at the site root with the ``pages`` namespace.
        include((landing_pages_application.urlpatterns, "pages"), namespace="pages"),
    ),
    # ── Inertia/TSX platform routes (dashboard, products, settings, …) ─────
    # Mounted under /app/ so they are cleanly separated from Fusion HTML
    # marketing pages. The Inertia middleware (HandleInertiaRequests) should
    # wrap this route group in settings.MIDDLEWARE via a conditional or
    # by registering it only for this prefix — see plan PL-247 / PL-252.
    path("app/", include([
        path("dashboard/", inertia_views.DashboardView.as_view(), name="dashboard"),
        path("products/", inertia_views.ProductsView.as_view(), name="products"),
        path("settings/", inertia_views.SettingsView.as_view(), name="settings"),
        path("reports/", inertia_views.ReportsView.as_view(), name="reports"),
    ])),
    # 404 — Wagtail serves unknown page paths, so this only catches admin/API misses
    path("404/", TemplateView.as_view(template_name="pages/404.html"), name="error-404"),
]

# These finder routes must precede Wagtail's catch-all: otherwise a request
# for /static/... is treated as a page path and Wagtail returns its 404. The
# finder route is kept available in every mode for deterministic health checks
# and local fallback; production proxies should still serve STATIC_ROOT
# directly after collectstatic.
urlpatterns += staticfiles_urlpatterns()
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# ── Fusion introspection dashboard + API (plugin map, tracker) ──────────
if fusion_introspection_urls is not None:
    urlpatterns += fusion_introspection_urls()

# Wagtail is deliberately last because it owns the remaining document paths.
urlpatterns += [path("", include(wagtail_urls))]
