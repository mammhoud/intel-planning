"""
Custom Platforms Landing backend settings.

A self-contained Django + Wagtail configuration for the landing-only slice of
the ASTRO migration. Unlike the shared ``configs.default`` layer used by the
full CMS sites, this module keeps the landing backend standalone so it can be
deployed side-by-side with the Astro frontend without wiring the entire Fusion
workspace.
"""

import os
from email.utils import parseaddr
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ── Layered config cascade ───────────────────────────────────────────────────
# Sources env-read *defaults* from the project configs dir (configs/README.md):
# shared Env YAML → configs/*.yml → Env/_site.yml → .env, with environment
# variables always winning. The cascade is optional sugar — a container or
# checkout without configs/ behaves exactly as before (env-only).
# See libs/django-fusion/src/django_fusion/config/project.py.
try:
    from django_fusion.config.project import load_config

    _cascade = load_config(BASE_DIR)
except Exception:  # pragma: no cover — cascade is optional; never break boot
    _cascade = None


def _cfg(key: str, default=None):
    """Return a cascade value (env already wins inside the cascade) or default."""
    if _cascade is None:
        return default
    value = _cascade.get(key, default)
    return default if value is None else value


def _cfg_list(key: str, default: str) -> str:
    """Return a cascade list/string as a comma-joined string or default."""
    value = _cfg(key, None)
    if isinstance(value, (list, tuple)):
        return ",".join(str(item) for item in value)
    if value:
        return str(value)
    return default


SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "structa-main-dev-key")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
# Default to backend + localhost only (secure fallback). Production
# docker-compose.yml sets DJANGO_ALLOWED_HOSTS explicitly with the public
# domains appended, so this default never tightens a deployed site.
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS",
        _cfg_list("SITE.allowed_hosts", "localhost,127.0.0.1,structa-main-backend,structa-main-frontend"),
    ).split(",")
    if host.strip()
]

# ── Proxy trust ─────────────────────────────────────────────────────────────
# The site is served behind Traefik (traefik-net) and the Astro container, so
# REMOTE_ADDR is a proxy address, not the visitor's. Only peers inside these
# networks may supply X-Forwarded-For, and the header is read right to left
# (a client can prepend spoofed entries, never the real peer Traefik appends).
# Override with a comma-separated CIDR list when the proxy runs elsewhere.
TRUSTED_PROXY_NETWORKS = [
    network.strip()
    for network in os.environ.get(
        "TRUSTED_PROXY_NETWORKS",
        "127.0.0.0/8,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,::1/128,fc00::/7,fe80::/10",
    ).split(",")
    if network.strip()
]

INSTALLED_APPS = [
    # Unfold must precede django.contrib.admin so its admin templates win.
    "unfold",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.sites",
    "django.contrib.staticfiles",
    "django.contrib.humanize",  # mfa/webauthn authenticator list uses |naturaltime
    # HTMX
    "django_htmx",
    # Channels — WebSocket support for real-time chat (P1: WebSocket upgrade).
    # Reuses the same Redis broker already configured for dramatiq.
    "channels",
    # Redis cache backend (P1 #3: Redis Cluster support).
    "django_redis",
    # Auth — django-allauth (headless API + social providers). The React
    # reference (cms-fusion frontend) used /auth/login JSON endpoints; here
    # allauth's headless API serves the same shape: POST /api/auth/login,
    # /api/auth/session, /api/auth/logout + provider redirects, consumed by
    # the Alpine login modal on both render roads.
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.github",
    "allauth.socialaccount.providers.google",
    # MFA — TOTP authenticator app + WebAuthn passkeys/security keys (the
    # ``allauth.mfa.webauthn`` module is part of allauth.mfa; fido2 is the
    # only extra dependency and it is installed). ``allauth.headless`` mounts
    # the same 2FA flows through the /api/auth/* endpoints the Alpine login
    # modal consumes (gated on allauth.mfa being installed), so both render
    # roads cover the journey.
    "allauth.mfa",
    "allauth.headless",
    # Wagtail
    "wagtail.contrib.forms",
    "wagtail.contrib.redirects",
    "wagtail.contrib.settings",
    "wagtail.embeds",
    "wagtail.sites",
    "wagtail.users",
    "wagtail.snippets",
    "wagtail.documents",
    "wagtail.images",
    "wagtail.search",
    "wagtail.admin",
    "wagtail",
    "modelcluster",
    "taggit",
    # django-fusion — unified fragment/layout rendering pipeline
    "django_fusion",
    # Product plugins — shared infrastructure first (permissions, display
    # conditions, catalogue, add_plugin CLI), then the four product plugins.
    # core must be importable before apps.content models load because
    # NavigationLink inherits its abstract DisplayConditionMixin.
    "core",
    "plugins.learning",
    "plugins.ecomm",
    "plugins.blog",
    "plugins.portfolio",
    "plugins.events",
    # django-dramatiq — background workers (rundramatiq) consuming the Redis
    # task broker; powers queued email delivery via plugins.workers.*
    "django_dramatiq",
    # django-webpack-loader — serves versioned bundles (webpack/structa-landing.config.js)
    "webpack_loader",
    # django-extensions — management commands (graph_models ERD, shell_plus, etc.)
    "django_extensions",
    # Landing apps (structa-lms-style organization)
    "apps.content",  # StreamField blocks + block templates
    "apps.pages",  # Wagtail page models + page templates + seed
    "apps.handlers",  # PageHandler views (HTMX fragment rendering)
    "apps.auth",  # Allauth auth adapters + templates (LandingAuthAdapter + social)
    # "apps.events" removed — event models were replaced by plugins.events.
    # apps.events stays on disk as an importable package (apps.events.payments
    # is shared payment infrastructure) but its models are no longer installed.
    # plugins.learning moved from apps.learning — AppConfig label pinned to
    # "learning" so the migration graph and every FK/content-type string is
    # unchanged by the move.
    # TaskExecution remains in apps.tasks; worker implementations live in
    # plugins.workers and are loaded explicitly below.
    "apps.tasks",
    # Merged LMS apps (from structa-lms) — components templatetag helpers and
    # the shared domain model layer (contacts, locations, newsletter, teams).
    "apps.components",
    "apps.domain",
    "apps.chat",
    # GraphQL — read-only public API for the Astro road + external clients.
    # `graphene_django` exposes models through `/graphql/` (graphql_api.schema).
    "graphene_django",
]

# ── Operit admin theme (Unfold) ─────────────────────────────────────────────
# One palette across the public site, Wagtail admin and Django admin.  The
# values live in core.theme (mirrored by assets/static/css/admin_theme.css and
# frontend/src/styles/globals.css) so every surface reads the same tokens.
from core.theme import UNFOLD_SITE_LOGO, unfold_colors  # noqa: E402

UNFOLD = {
    "SITE_TITLE": "Operit Admin",
    "SITE_HEADER": "Operit Admin",
    "SITE_SUBHEADER": "Custom Platforms control room",
    "SITE_URL": "/",
    "SITE_LOGO": UNFOLD_SITE_LOGO,
    "COLORS": unfold_colors(),
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "SHOW_LANGUAGES": False,
}

# ── Dramatiq worker broker ───────────────────────────────────────────────────
# django-dramatiq must be told to use the Redis broker explicitly; without
# this it imports every dramatiq broker module (incl. RabbitMQ, which needs
# the optional `pika` dependency) at AppConfig.ready() and crashes. Mirror of
# Clients/configs/base/cache.py for the standalone landing settings.
_REDIS_BROKER_URL = os.environ.get(
    "DRAMATIQ_BROKER_URL",
    os.environ.get("REDIS_URL", "redis://localhost:6379/1"),
)
DRAMATIQ_BROKER = {
    "BROKER": "dramatiq.brokers.redis.RedisBroker",
    "OPTIONS": {
        "url": _REDIS_BROKER_URL,
    },
    "MIDDLEWARE": [
        "dramatiq.middleware.AgeLimit",
        "dramatiq.middleware.TimeLimit",
        "dramatiq.middleware.Callbacks",
        "dramatiq.middleware.Retries",
        "django_dramatiq.middleware.AdminMiddleware",
        "django_dramatiq.middleware.DbConnectionsMiddleware",
    ],
}
FUSION_TASKS = {
    "BACKEND": "django_fusion.tasks.backends.dramatiq.DramatiqBackend",
    "BROKER_URL": _REDIS_BROKER_URL,
}

# ── Channels / WebSocket ──────────────────────────────────────────────────────
# Real-time chat: WebSocket connections are routed through the same Redis
# broker already used by dramatiq, so no new infrastructure is required.
# During tests, fall back to the in-memory channel layer (no Redis needed).
import sys as _sys

ASGI_APPLICATION = "asgi.application"
if "test" in _sys.argv or "pytest" in _sys.modules:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels.layers.InMemoryChannelLayer",
        },
    }
else:
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels_redis.core.RedisChannelLayer",
            "CONFIG": {
                "hosts": [_REDIS_BROKER_URL],
            },
        },
    }

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # Serve /static/ from STATIC_ROOT in production (traefik routes /static
    # to Django; staticfiles_urlpatterns() is debug-only). whitenoise is a
    # declared dependency — wire it here so backend-rendered pages get their
    # compiled fusion.css after `make css` + collectstatic.
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    # Skeleton performance metrics + cache warmup (opt-in via FUSION_SKELETON)
    "django_fusion.fragments.skeleton.middleware.SkeletonMetricsMiddleware",
    "django_fusion.fragments.skeleton.middleware.SkeletonCacheWarmupMiddleware",
    # Shared django-fusion language contract: query → session → cookie →
    # negotiated/default language, with the configured Django cookie settings.
    "django_fusion.core.middlewares.language.DefaultLanguageMiddleware",
    "wagtail.contrib.redirects.middleware.RedirectMiddleware",
    "apps.handlers.middleware.LandingCorsMiddleware",
    # Inertia.js — decorates Inertia-shaped responses (X-Inertia header,
    # Vary: X-Inertia, redirect targets). Fusion HTML responses are
    # untouched because they never carry the X-Inertia header.
    "django_fusion.integrations.inertia.middleware.HandleInertiaRequests",
]

ROOT_URLCONF = "urls"

# Everything this site ships — templates, styles, bundles, locale — lives
# INSIDE Clients/custom-platform (BASE_DIR). These paths were
# `BASE_DIR.parent / …` before the structa-landing → custom-platform rename, which
# silently pointed at Clients/assets and Clients/templates
# (directories that do not exist): four TEMPLATES entries and the component
# manifest path never resolved. Keep every path project-local.
_ASSETS_DIR = BASE_DIR / "assets"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            # Consolidated project templates (created on demand; nonexistent
            # dirs are ignored by Django).
            _ASSETS_DIR / "templates",
            _ASSETS_DIR / "templates" / "pages",
            # Project-root templates — auth surfaces (account, allauth, mfa,
            # socialaccount) and task center.
            BASE_DIR / "templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                # Exposes LANGUAGE_CODE / LANGUAGE_BIDI so base.html can render
                # <html lang> + dir from the active (cookie-selected) language.
                "django.template.context_processors.i18n",
                # Exposes fusion_languages / fusion_languages_json /
                # fusion_language_dirs_json — the seeded SiteLanguage catalog,
                # so templates never hardcode codes, flags, or directions.
                "apps.content.context_processors.fusion_languages",
                # Navigation for EVERY render: ``nav_items`` (Wagtail header
                # menu via LandingModule, translated) + ``footer_groups``
                # (SiteSettings-managed columns). View context still wins.
                "apps.content.context_processors.navigation",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "wagtail.contrib.settings.context_processors.settings",
                # django-fusion asset stacks context processor — injects
                # FUSION_DEFAULT_STACKS into template context so {% asset_stack_top
                # %} / {% asset_stack_bottom %} auto-inject works without explicit tags.
                "django_fusion.contrib.assets.context_processors.fusion_assets_context",
            ],
            "libraries": {
                # django-fusion component tags (comp, slot, prop, var) — registered
                # so `{% load components %}` works, mirroring configs/base/templates.py.
                "components": "django_fusion.comp.tags.components",
                # django-fusion skeleton tags — {% load fusion_skeleton %}
                "fusion_skeleton": "django_fusion.comp.tags.fusion_skeleton",
                # django-fusion asset tags — {% load fusion_assets %}
                "fusion_assets": "django_fusion.comp.tags.fusion_assets",
            },
        },
    },
]

WSGI_APPLICATION = "wsgi.application"

# allauth headless URL patterns carry no trailing slash (e.g.
# /api/auth/browser/v1/auth/login). With APPEND_SLASH=True the common
# middleware tries to 301-redirect POST bodies — a RuntimeError — so slash
# appending is disabled. All landing routes declare their slashes explicitly
# and Wagtail serves its own tree without relying on APPEND_SLASH.
APPEND_SLASH = False

# ── Database ───────────────────────────────────────────────────────
# Database selection is wired by *type* through the project config cascade
# (configs/database.yml — DATABASE.type: sqlite | postgres), with environment
# variables always winning:
#
#   DB_TYPE=sqlite|postgres   → authoritative shortcut (used by Compose/CI)
#   DJANGO_DB_ENGINE          → django.db.backends.postgresql forces postgres
#   USE_POSTGRES=1            → legacy flag, forces postgres
#   DATABASE.type (cascade)   → fallback when no env var is set
#
# The active type picks its connection map from the cascade
# (DATABASE.sqlite / DATABASE.postgres), so forcing a type via env always
# resolves the right name/user/host/port. Postgres connects to the shared
# ``postgres`` container (application/databases) with this site's own database
# (DB_NAME_LANDING → db_structa_landing); the password comes from .env
# (POSTGRES_PASSWORD / DJANGO_DB_PASSWORD) — never from YAML.
_db_type = os.environ.get("DB_TYPE", "").strip().lower()
if _db_type == "sqlite":
    _use_postgres = False
elif _db_type in ("postgres", "postgresql"):
    _use_postgres = True
else:
    _use_postgres = (
        os.environ.get("DJANGO_DB_ENGINE", "") == "django.db.backends.postgresql"
        or os.environ.get("USE_POSTGRES", "0") == "1"
        or str(_cfg("DATABASE.type", "sqlite")).lower() in {"postgres", "postgresql"}
    )

if _use_postgres:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("DJANGO_DB_NAME") or _cfg("DATABASE.postgres.name", "db_structa_landing"),
            "USER": os.environ.get("DJANGO_DB_USER") or _cfg("DATABASE.postgres.user", "admin"),
            "PASSWORD": os.environ.get("DJANGO_DB_PASSWORD") or _cfg("DATABASE.postgres.password", ""),
            "HOST": os.environ.get("DJANGO_DB_HOST") or _cfg("DATABASE.postgres.host", "postgres"),
            "PORT": os.environ.get("DJANGO_DB_PORT") or str(_cfg("DATABASE.postgres.port", "5432")),
        }
    }
    _replica_host = os.environ.get("DJANGO_DB_REPLICA_HOST") or _cfg(
        "DATABASE.replica.host", ""
    )
    if _replica_host:
        DATABASES["replica"] = {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("DJANGO_DB_REPLICA_NAME") or DATABASES["default"]["NAME"],
            "USER": os.environ.get("DJANGO_DB_REPLICA_USER") or DATABASES["default"]["USER"],
            "PASSWORD": os.environ.get("DJANGO_DB_REPLICA_PASSWORD") or DATABASES["default"]["PASSWORD"],
            "HOST": _replica_host,
            "PORT": os.environ.get("DJANGO_DB_REPLICA_PORT") or str(_cfg("DATABASE.replica.port", "5432")),
        }
    else:
        # No replica configured — reads route to default (same primary).
        DATABASES["replica"] = dict(DATABASES["default"])
else:
    _db_sqlite_name = os.environ.get("DJANGO_DB_PATH")
    if _db_sqlite_name:
        _db_sqlite_path = Path(_db_sqlite_name)
    else:
        _db_sqlite_path = Path(_cfg("DATABASE.sqlite.name", "")) if _cfg("DATABASE.sqlite.name", "") else BASE_DIR / "db.sqlite3"
        if not _db_sqlite_path.is_absolute():
            _db_sqlite_path = BASE_DIR / _db_sqlite_path
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": _db_sqlite_path,
        },
        # ── Read replica (multi-region) ──────────────────────────────
        # ``ReadWriteRouter`` (core/db_routers.py) routes reads to this
        # database and writes to ``default``.  When no replica host is
        # configured (local/dev), it falls back to the same file as
        # ``default`` — reads just go to the same SQLite file, which is
        # harmless and keeps dev/staging working without a Postgres
        # read replica.  In production set ``DJANGO_DB_REPLICA_HOST``
        # (and optionally ``DJANGO_DB_REPLICA_PORT``) to point at a
        # read replica for read-scale across regions.
        "replica": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": _db_sqlite_path,
        }
    }

SITE_ID = 1

# ── Auth (django-allauth headless) ────────────────────────────────
AUTHENTICATION_BACKENDS = [
    # Needed to log in by username in Django admin, regardless of allauth
    "django.contrib.auth.backends.ModelBackend",
    # `allauth` specific authentication methods, such as login by email
    "allauth.account.auth_backends.AuthenticationBackend",
]

ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
# Mandatory email verification: signups must confirm their address before
# they can log in (the branded confirmation email + /accounts/confirm-email/
# flow carry that step). Production behaviour, on by default.
ACCOUNT_EMAIL_VERIFICATION = "mandatory"
ACCOUNT_LOGIN_BY_CODE_ENABLED = False
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True

# Adapters — custom structa-landing adapters for HTMX/Alpine templates
ACCOUNT_ADAPTER = "apps.auth.adapters.LandingAuthAdapter"
SOCIALACCOUNT_ADAPTER = "apps.auth.adapters.LandingSocialAccountAdapter"

# ── Two-factor authentication (allauth.mfa) ───────────────────────
# TOTP authenticator app + recovery codes + WebAuthn passkeys/security keys.
# Passkeys use the WebAuthn browser flow (fido2 installed); in dev they need
# the insecure-origin escape hatch because localhost is not a secure context.
MFA_SUPPORTED_TYPES = ["recovery_codes", "totp", "webauthn"]
MFA_PASSKEY_LOGIN_ENABLED = True
MFA_WEBAUTHN_ALLOW_INSECURE_ORIGIN = DEBUG

# Dual-mode auth: the headless API (/api/auth/*, consumed by the Alpine login
# modal on both render roads) AND server-rendered allauth pages (/accounts/*,
# login / signup / password reset / email management / confirmation). Keeping
# HEADLESS_ONLY=False lets both coexist — pages for no-JS/progressive flows,
# JSON endpoints for the modal.
HEADLESS_ONLY = False

# Server-rendered allauth page URLs (fallback for non-JS + full-page flows).
# The modal posts to /api/auth/browser/v1/auth/login directly; these URLs are
# used by login_required redirects and the account management pages.
ACCOUNT_LOGIN_URL = "/accounts/login/"
ACCOUNT_SIGNUP_URL = "/accounts/signup/"
ACCOUNT_EMAIL_URL = "/accounts/email/"
ACCOUNT_PASSWORD_CHANGE_URL = "/accounts/password/change/"
ACCOUNT_PASSWORD_RESET_URL = "/accounts/password/reset/"

# Branded transactional email. Console backend in dev so the messages render to
# the server log (visible in the preview run); swap to SMTP in production via
# EMAIL_BACKEND/EMAIL_HOST/… env vars (see .env.example — Gmail SMTP for
# operit.softwares@gmail.com).
DEFAULT_FROM_EMAIL = os.environ.get(
    "DEFAULT_FROM_EMAIL",
    _cfg("SITE.default_email", "Custom Platforms <operit.softwares@gmail.com>"),
)
EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
EMAIL_SUBJECT_PREFIX = ""  # subjects already carry the brand via templates

# Gmail SMTP (operit.softwares@gmail.com) — populated from env so no secrets live
# in the repo. The values only take effect once EMAIL_BACKEND is set to the SMTP
# backend; they stay inert while the console backend is the dev default.
EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "true").lower() in {"1", "true", "yes", "on"}
EMAIL_USE_SSL = os.environ.get("EMAIL_USE_SSL", "false").lower() in {"1", "true", "yes", "on"}
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
SERVER_EMAIL = os.environ.get("SERVER_EMAIL", DEFAULT_FROM_EMAIL)

# Admin notification recipients for background jobs (contact requests, weekly
# stats). ``ADMINS`` is Django's standard list of (name, email) tuples; the
# background tasks iterate it as tuples, so keep the shape consistent. Default
# to the site's From address so local/contact notifications have a real,
# inspectable recipient; production can override with a comma-separated list.
_ADMIN_EMAILS = os.environ.get("ADMIN_EMAILS", "").strip()
if not _ADMIN_EMAILS:
    _ADMIN_EMAILS = parseaddr(DEFAULT_FROM_EMAIL)[1]
ADMINS = [
    ("Site admin", address.strip())
    for address in _ADMIN_EMAILS.split(",")
    if "@" in address
]
MANAGERS = ADMINS

# ── Newsletter provider (Mailchimp / Brevo / webhook) ─────────────
# NEWSLETTER_PROVIDER selects the sync target for NewsletterSubscriber
# signups: "" (off), "mailchimp", "brevo", or "webhook". The subscribe API
# pushes every signup to the provider (idempotent) and the
# sync_newsletter_provider management command bulk-exports the whole list.
# All values come from env so no secrets live in the repo.
NEWSLETTER_PROVIDER = os.environ.get("NEWSLETTER_PROVIDER", "")
NEWSLETTER_MAILCHIMP_API_KEY = os.environ.get("NEWSLETTER_MAILCHIMP_API_KEY", "")
NEWSLETTER_MAILCHIMP_LIST_ID = os.environ.get("NEWSLETTER_MAILCHIMP_LIST_ID", "")
NEWSLETTER_MAILCHIMP_SERVER_PREFIX = os.environ.get("NEWSLETTER_MAILCHIMP_SERVER_PREFIX", "us1")
NEWSLETTER_BREVO_API_KEY = os.environ.get("NEWSLETTER_BREVO_API_KEY", "")
NEWSLETTER_BREVO_LIST_ID = os.environ.get("NEWSLETTER_BREVO_LIST_ID", "")
NEWSLETTER_WEBHOOK_URL = os.environ.get("NEWSLETTER_WEBHOOK_URL", "")

# CORS: the Astro frontend (:4321) posts credentials to the headless API.
# The LandingCorsMiddleware already allows credentialed reads on the landing
# routes; the allauth headless API answers on /api/auth/* so we permit that
# origin list there too.
ALLAUTH_CORS_ORIGIN_WHITELIST = [
    o.strip()
    for o in os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:4321,http://localhost:3000").split(",")
    if o.strip()
]

# CSRF: the Astro dev server proxies /accounts/* to this backend, so the
# browser's Origin header on form POSTs is the Astro origin (:3000) while the
# proxied Host is :8074. Those Astro origins must be trusted or every auth
# form 403s with "Origin checking failed". The backend's own origins are
# included too (same-host form posts), plus any env-provided entries.
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8074",
    "http://127.0.0.1:8074",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    *[o.strip() for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()],
]

# Social providers — GitHub + Google. Client IDs/secrets come from env vars;
# in dev both accept the login flow and redirect back to the callback.
# Values are read at request time so empty IDs simply disable the button.
SOCIALACCOUNT_PROVIDERS = {
    "github": {
        "APP": {
            "client_id": os.environ.get("GITHUB_CLIENT_ID", ""),
            "secret": os.environ.get("GITHUB_CLIENT_SECRET", ""),
        },
        "SCOPE": ["read:user", "user:email"],
    },
    "google": {
        "APP": {
            "client_id": os.environ.get("GOOGLE_CLIENT_ID", ""),
            "secret": os.environ.get("GOOGLE_CLIENT_SECRET", ""),
        },
        "SCOPE": ["profile", "email"],
    },
}

# The login URL drives redirect-after-login targets. For headless mode the
# modal handles redirects itself; LOGIN_REDIRECT_URL is used by the Django
# admin fallback.
LOGIN_REDIRECT_URL = "/"

# ── Learning commerce ─────────────────────────────────────────────
# The learning core owns entitlements independently of payment providers.
# Checkout stays disabled until a provider is explicitly configured, avoiding
# false-positive commercial flows in local/dev environments.
LEARNING_PAYMENT_PROVIDER = os.environ.get("LEARNING_PAYMENT_PROVIDER", "")
LEARNING_PAYMENT_ENABLED = bool(LEARNING_PAYMENT_PROVIDER)
LEARNING_COURSE_CURRENCY = os.environ.get("LEARNING_COURSE_CURRENCY", "USD")
# Unified catalog currency — one setting drives products + courses + editions
# pricing across both websites. Products fall back to it when no per-record
# currency is set (see apps/content/models/products.py).
FUSION_DEFAULT_CURRENCY = os.environ.get("FUSION_DEFAULT_CURRENCY", "USD")

# Shop checkout payment provider. ``mock`` captures immediately, which makes
# the local/test checkout a complete, inspectable payment path without
# external credentials. Production can switch to ``stripe``/``paypal`` and
# provide the same keys the events ticketing flow uses.
ECOMM_PAYMENT_PROVIDER = os.environ.get("ECOMM_PAYMENT_PROVIDER", "mock")

# ── Events commerce ────────────────────────────────────────────────
# Event checkout hands off to a payment provider (``apps.events.payments``).
# ``mock`` is the zero-configuration default: it captures immediately, so the
# registration flow is complete without external accounts. Point it at
# ``stripe`` or ``paypal`` once those are configured.
EVENTS_PAYMENT_PROVIDER = os.environ.get("EVENTS_PAYMENT_PROVIDER", "mock")
EVENTS_CURRENCY = os.environ.get("EVENTS_CURRENCY", "EUR")
STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")
PAYPAL_CLIENT_ID = os.environ.get("PAYPAL_CLIENT_ID", "")
PAYPAL_CLIENT_SECRET = os.environ.get("PAYPAL_CLIENT_SECRET", "")
PAYPAL_API_BASE = os.environ.get("PAYPAL_API_BASE", "https://api-m.sandbox.paypal.com")
# login_required redirects land on the server-rendered page (browser flow);
# the headless API is still consumed directly by the Alpine modal.
LOGIN_URL = "/accounts/login/"
ACCOUNT_LOGOUT_REDIRECT_URL = "/"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ── i18n ───────────────────────────────────────────────────────────
from django.utils.translation import gettext_lazy as _

LANGUAGE_CODE = os.environ.get("LANGUAGE_CODE", "en")
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Shared Django/Wagtail language catalog. The Wagtail SiteLanguage snippet
# controls editorial visibility; these settings validate requests and provide
# the default catalog before snippets are seeded.
FUSION_LANGUAGES = [
    ("en", _("English")),
    ("ar", _("Arabic")),
    ("sv", _("Swedish")),
    ("fr", _("French")),
    ("de", _("German")),
    ("es", _("Spanish")),
    ("pt", _("Portuguese")),
]
LANGUAGES = FUSION_LANGUAGES
LANGUAGE_SESSION_KEY = os.environ.get("LANGUAGE_SESSION_KEY", "_language")
LANGUAGE_COOKIE_NAME = os.environ.get("LANGUAGE_COOKIE_NAME", "django_language")
LANGUAGE_COOKIE_AGE = int(os.environ.get("LANGUAGE_COOKIE_AGE", str(60 * 60 * 24 * 365)))
LANGUAGE_COOKIE_DOMAIN = os.environ.get("LANGUAGE_COOKIE_DOMAIN") or None
LANGUAGE_COOKIE_PATH = os.environ.get("LANGUAGE_COOKIE_PATH", "/")
LANGUAGE_COOKIE_SECURE = os.environ.get("LANGUAGE_COOKIE_SECURE", "0").lower() in {"1", "true", "yes", "on"}
LANGUAGE_COOKIE_HTTPONLY = os.environ.get("LANGUAGE_COOKIE_HTTPONLY", "0").lower() in {"1", "true", "yes", "on"}
LANGUAGE_COOKIE_SAMESITE = os.environ.get("LANGUAGE_COOKIE_SAMESITE", "Lax")

# Supported languages — mirrors the Astro frontend translations module.
# Swedish (sv) added per request; Arabic (ar) has full RTL support.
from django.utils.translation import gettext_lazy as _

LANGUAGES = [
    ("en", _("English")),
    ("ar", _("Arabic")),
    ("sv", _("Swedish")),
    ("fr", _("French")),
    ("de", _("German")),
    ("es", _("Spanish")),
    ("pt", _("Portuguese")),
]
LANGUAGES_BIDI = ["ar"]

# Wagtail's native locale model is enabled alongside the landing overlay
# contract. The page tree remains English-canonical, while editors can add
# native Wagtail translations and the Astro road can use PageTranslation.
WAGTAIL_I18N_ENABLED = True
WAGTAIL_CONTENT_LANGUAGES = LANGUAGES
WAGTAIL_I18N_LOCALE_MODEL = "wagtailcore.Locale"

# Locale paths — Django scans these for .po translation files.
# The catalogs live beside settings.py in backend/locale (BASE_DIR is the
# structa-landing project root, so the backend subdir is explicit).
LOCALE_PATHS = [
    BASE_DIR / "backend" / "locale",
]

# The shared django-fusion middleware above owns query/session/cookie/header
# negotiation for both full documents and HTMX fragments. Keep this settings
# module free of a second locale resolver.

# i18n URL pattern — when True, Django prefixes URLs with the language code
# (e.g. /en/about/, /ar/about/). The landing site uses cookie-based switching
# so all routes stay at root; set False for single-domain cookie switching.
USE_I18N_URL_PATTERNS = False

# ── Static / Media ─────────────────────────────────────────────────
STATIC_URL = "/static/"
# Static files are owned by this standalone landing backend. Keep source and
# collected paths beside settings.py so local Django, the Docker image, and
# the proxy all resolve the same product screenshots and compiled CSS.
# The full read → output → deploy reference (STATICFILES_DIRS / STATIC_ROOT /
# MEDIA_ROOT / bundles / fusion.css / Docker volumes) lives in
# configs/defaults.yml under ``STATIC:`` and is printed by `make config-show`.
_BACKEND_DIR = Path(__file__).resolve().parent
STATIC_ROOT = _BACKEND_DIR / "assets" / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = _BACKEND_DIR / "assets" / "media"

# Source assets are split between the backend-owned preview captures and the
# shared landing assets. Keep both directories separate from STATIC_ROOT so
# Django's development finder and collectstatic see the same CSS, favicon, and
# product media used by the Astro and Wagtail roads.
_BACKEND_STATIC_DIR = _BACKEND_DIR / "assets" / "static"
_SHARED_STATIC_DIR = BASE_DIR / "assets" / "static"
STATICFILES_DIRS = [
    path for path in (_BACKEND_STATIC_DIR, _SHARED_STATIC_DIR) if path.exists()
]

# ── CDN / static serving ─────────────────────────────────────────────
# WhiteNoise (declared dependency) serves /static/ in production. Compression
# + immutable cache headers keep the compiled bundles small and cacheable.
# CDN_URL, when set (e.g. https://cdn.custom-platform/static/), prefixes every
# STATIC_URL reference so rendered HTML points at the CDN edge instead of the
# origin. Leave unset for local/dev — /static/ is served by WhiteNoise directly.
_CDN_URL = os.environ.get("CDN_URL", "")
STATIC_URL = _CDN_URL.rstrip("/") + "/static/" if _CDN_URL else "/static/"
WHITENOISE_USE_FINDERS = True
WHITENOISE_AUTOREFRESH = True  # dev convenience; False in production builds
WHITENOISE_MAX_AGE = 31536000  # 1 year — fingerprinted bundles are immutable
WHITENOISE_COMPRESSION_EXTENSIONS = [
    ".css", ".js", ".svg", ".woff2", ".woff", ".ttf", ".eot", ".ico", ".json",
]
WHITENOISE_COMPRESS_EXTENSIONS = True  # serve .br / .gz when available
WHITENOISE_MIMETYPES = {
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".ttf": "font/ttf",
    ".eot": "application/vnd.ms-fontobject",
    ".svg": "image/svg+xml",
}

# ── GraphQL ──────────────────────────────────────────────────────────
# Read-only public GraphQL API at /graphql/ (graphiql enabled in DEBUG).
# `graphql_api.schema` is the single type root. Keep the surface narrow
# (pages, articles, carts, orders) until P3b adds provisioning mutations.
GRAPHENE = {
    "SCHEMA": "graphql_api.schema",
    "SCHEMA_OUTPUT": "schema.graphql",  # `manage.py graphql_schema` writes here
    "MIDDLEWARE": [],  # no auth middleware yet — read-only surface
}

# ── Wagtail ────────────────────────────────────────────────────────
# Identity defaults come from the project config cascade (configs/admin.yml +
# configs/site.yml) so the admin panel and domains stay in one place; env vars
# still win. Proxy contract: /admin → Wagtail login, /django-admin → Django
# admin login (see application/proxy/README.md).
WAGTAIL_SITE_NAME = os.environ.get(
    "WAGTAIL_SITE_NAME",
    _cfg("SITE.wagtail_site_name", _cfg("ADMIN.wagtail_site_name", "Custom Platforms")),
)
WAGTAILADMIN_BASE_URL = os.environ.get(
    "WAGTAILADMIN_BASE_URL",
    _cfg("ADMIN.wagtailadmin_base_url", "http://localhost:8074"),
)
# SITE_URL is consumed by the invitation / newsletter / profile link builders
# to produce absolute URLs in outbound email (InvitationService, newsletter
# confirm/unsubscribe, Person.profile_url). Derive it from the admin base URL
# unless explicitly overridden — env always wins, matching the cascade
# contract. Without this the invitation links render as relative ``/invite/…``
# paths that break for email recipients.
SITE_URL = os.environ.get("SITE_URL", WAGTAILADMIN_BASE_URL)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SILENCED_SYSTEM_CHECKS = [
    "treebeard.E001",
]

# ── Webpack Loader (django-webpack-loader) ────────────────────────
# Reads the bundles.json produced by webpack/structa-landing.config.js.
# Templates use {% render_bundle 'landing' 'css' %} / 'js' %}.
#
# LOADER_CLASS: the tolerant django-fusion loader renders the page WITHOUT
# bundle links (one logged warning) when bundles.json is absent — a fresh
# checkout before `make build-assets` must not 500 every render road.
WEBPACK_LOADER = {
    "DEFAULT": {
        "BUNDLE_DIR_NAME": "bundles/",
        "STATS_FILE": str(BASE_DIR / "backend" / "assets" / "static" / "bundles" / "bundles.json"),
        "LOADER_CLASS": "django_fusion.plugins.webpack.tolerant.TolerantWebpackLoader",
    }
}

# ── Fusion Asset Pipeline ──────────────────────────────────────────
# Mirrors the Astro frontend bundler output so both Django template tags
# ({% fusion_top_assets %}) and the Astro build (vite) emit the same URLs.
# Served via: GET /apis/assets/
FUSION_ASSETS = {
    "top": {
        "preconnect": [
            "https://fonts.googleapis.com",
            "https://fonts.gstatic.com",
        ],
        "fonts": [
            "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Public+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap",
        ],
        "css": [],
    },
    "bottom": {
        "js": [],
    },
}

FUSION_PIPELINE = {
    "enabled": True,
    # Webpack bundles (webpack/structa-landing.config.js →
    # backend/assets/static/bundles/bundles.json) are merged into the
    # unified asset manifest served at GET /apis/assets/ so the Astro road
    # preloads the same Django-road bundles (single bundle source).
    # ``render_first_gates_assets`` ties asset loading to the render-first
    # flag: in data-api mode (FUSION_RENDER_FIRST=0) the webpack/skeleton
    # links are trimmed from the manifest; render-first serves them.
    "render_first_gates_assets": True,
    "webpack": {
        "enabled": True,
        "stats_file": str(BASE_DIR / "backend" / "assets" / "static" / "bundles" / "bundles.json"),
        "bundle_dir": "bundles/",
    },
    "components": {
        "enabled": True,
        "manifest_path": str(_ASSETS_DIR / "static" / "components" / "manifest.json"),
    },
    "static_url": STATIC_URL,
}

# ── Fusion Analyzer (Skeleton Manifest Generation) ──────────────────
# Opt-in: disabled by default. When enabled, the analyzer emits per-page
# skeleton manifests consumed by the frontend SkeletonBridge.
# See: libs/django-fusion/docs/analyzer-skeleton.md
FUSION_ANALYZER = {
    "ENABLED": os.environ.get("FUSION_ANALYZER_ENABLED", "1") == "1",
    "SKELETON_AUTO_DETECT": os.environ.get("FUSION_SKELETON_AUTO_DETECT", "1") == "1",
    "SKELETON_DEFAULT_VARIANT": os.environ.get("FUSION_SKELETON_DEFAULT_VARIANT", "line"),
    "EMIT_SKELETON_MANIFEST": os.environ.get("FUSION_EMIT_SKELETON_MANIFEST", "1") == "1",
    "SKELETON_MANIFEST_OUTPUT_PATH": os.environ.get(
        "FUSION_SKELETON_MANIFEST_OUTPUT_PATH",
        str(_ASSETS_DIR / "static" / "skeleton-manifest.json"),
    ),
    "CACHE_DURATION": int(os.environ.get("FUSION_ANALYZER_CACHE_DURATION", "3600")),
}

# ── Fusion Skeleton Resolver ────────────────────────────────────────
# Opt-in: disabled by default. Enables dynamic skeleton resolution with
# Django/Redis/Filesystem cache backends and optional startup warmup.
# See: libs/django-fusion/docs/analyzer-skeleton.md
FUSION_SKELETON = {
    "ENABLED": os.environ.get("FUSION_SKELETON_ENABLED", "1") == "1",
    "FIRST_PAINT_SKELETON": os.environ.get("FUSION_FIRST_PAINT_SKELETON", "1") == "1",
    "HTMX_SKELETON": os.environ.get("FUSION_HTMX_SKELETON", "1") == "1",
    "CACHE_BACKEND": os.environ.get("FUSION_SKELETON_CACHE_BACKEND", "django"),
    "CACHE_KEY_PREFIX": os.environ.get("FUSION_SKELETON_CACHE_KEY_PREFIX", "fusion:skeleton:"),
    "CACHE_TTL": int(os.environ.get("FUSION_SKELETON_CACHE_TTL", "3600")),
    "WARM_CACHE_ON_STARTUP": os.environ.get("FUSION_WARM_CACHE_ON_STARTUP", "1") == "1",
}

# ── Fusion Component Assets (Lazy Loading) ──────────────────────────
# Opt-in: disabled by default. Exposes per-component JS/CSS chunk maps
# for the FusionComponentLoader (IntersectionObserver-based lazy loading).
# See: libs/django-fusion/docs/analyzer-skeleton.md
FUSION_COMPONENT_ASSETS = {
    "ENABLED": os.environ.get("FUSION_COMPONENT_ASSETS_ENABLED", "1") == "1",
    "BUNDLES_JSON_PATH": os.environ.get(
        "FUSION_BUNDLES_JSON_PATH",
        str(BASE_DIR / "backend" / "assets" / "static" / "bundles" / "bundles.json"),
    ),
    "COMPONENT_MANIFEST_PATH": os.environ.get(
        "FUSION_COMPONENT_MANIFEST_PATH",
        str(BASE_DIR / "assets" / "static" / "components" / "manifest.json"),
    ),
    "PRELOAD_CRITICAL": os.environ.get("FUSION_PRELOAD_CRITICAL", "1") == "1",
    "LAZY_LOAD_BELOW_FOLD": os.environ.get("FUSION_LAZY_LOAD_BELOW_FOLD", "1") == "1",
    "CHUNK_SIZE_WARNING": int(os.environ.get("FUSION_CHUNK_SIZE_WARNING", str(100 * 1024))),
}

# ── Fusion Asset Stacks & Pluggable Pipelines (REC-01) ──────────────
# Opt-in: disabled by default. Defines named asset stacks with pipeline
# adapters (static, webpack, vite, astro, tailwind, bootstrap, scss, cdn,
# component, inline, package, django-static, stack).
# See: docs/plans/django-fusion/recommendations/assets-and-pipelines.md
FUSION_ASSET_STACKS = {
    # Base stack — static URLs from legacy FUSION_ASSETS
    "base": {
        "kind": "static",
        "layer": "framework",
        "assets": [
            {"url": "https://fonts.googleapis.com", "type": "preconnect", "layer": "reset"},
            {"url": "https://fonts.gstatic.com", "type": "preconnect", "layer": "reset"},
            {
                "url": "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Public+Sans:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap",
                "type": "font",
                "layer": "tokens",
            },
        ],
    },
    # Webpack bundles (Django-road)
    "webpack": {
        "kind": "webpack",
        "layer": "component",
        "stats_file": str(BASE_DIR / "backend" / "assets" / "static" / "bundles" / "bundles.json"),
        "optional": True,
    },
    # Component assets (co-located with templates)
    "components": {
        "kind": "component",
        "layer": "component",
        "optional": True,
    },
    # Tailwind via Vite (Astro-road) - optional for projects using Vite
    "tailwind": {
        "kind": "tailwind",
        "pipeline": "vite",
        "entry": "styles/globals.css",
        "layer": "framework",
        "optional": True,
    },
    # Astro build output
    "astro": {
        "kind": "astro",
        "layer": "page",
        "manifest": "dist/manifest.json",
        "optional": True,
    },
}

# Default stacks to include when no explicit stacks are requested
FUSION_DEFAULT_STACKS = ["base", "webpack", "components"]

# Optional: Custom layer weights (override defaults)
# FUSION_ASSET_LAYERS = {
#     "RESET": 0,
#     "TOKENS": 10,
#     "FRAMEWORK": 20,
#     "THEME": 30,
#     "LAYOUT": 40,
#     "PAGE": 50,
#     "COMPONENT": 60,
#     "OVERRIDE": 70,
#     "VENDOR": 80,
#     "FONT_LAYER": 90,
# }

# Optional: v2 manifest output settings
FUSION_ASSET_MANIFEST = {
    "OUTPUT_PATH": os.environ.get(
        "FUSION_ASSET_MANIFEST_OUTPUT_PATH",
        str(_ASSETS_DIR / "static" / "assets" / "manifest.json"),
    ),
    "VERSION": 2,
    "SERVING_MODE": "django-template",
    "APPROACH": "render",
}

# Optional: Workspace packages for PackagePipeline
FUSION_WORKSPACE_PACKAGES = {
    # "@operit/design-system": "packages/design-system/dist",
    # "fusion-js": "packages/fusion-js/dist",
}

# Optional: Presets for different environments
# FUSION_ASSET_PRESETS = {
#     "minimal": {"stacks": ["base"]},
#     "full": {"stacks": ["base", "webpack", "components", "tailwind"]},
# }

# ── Fragment contract (django-fusion HTMX navigation) ─────────────
# The single declaration every fragment road reads lives in
# apps/handlers/fragments.py; only deployment-level overrides belong here.
#
#   * options       — swap target/strategy/push-url/history/scroll/timeout.
#                     Published by GET /apis/fragments/ and consumed by the
#                     Astro build (HTMX attributes) + the fusion-js nav module.
#   * nav_link_attr — the attribute marking navigation links (data-fusion-nav).
#
# The fragment endpoint, args and guaranteed context keys are code-defined so
# `manage.py fragment_contract --check` can validate them against the tree.
# Env: FUSION_FRAGMENT_TARGET, FUSION_FRAGMENT_SWAP.
FUSION_FRAGMENTS = {
    "options": {
        "target": "#" + os.environ.get("FUSION_FRAGMENT_TARGET", "page-region"),
        "swap": os.environ.get("FUSION_FRAGMENT_SWAP", "innerHTML"),
        "push_url": os.environ.get("FUSION_FRAGMENT_PUSH_URL", "1") == "1",
        "history": True,
        "scroll": "top",
        "sse": True,
        "timeout_ms": int(os.environ.get("FUSION_FRAGMENT_TIMEOUT_MS", "15000")),
    },
    #: Links marked with this attribute get the post-swap active-state sync.
    "nav_link_attr": "data-fusion-nav",
}

# Display name rendered by every fragment/document (one source — the header,
# footer, document titles and the HTMX title sync all read this).
FUSION_SITE_NAME = os.environ.get("FUSION_SITE_NAME", "Custom Platforms")

# ── Fusion Render Mode (django-fusion settings config) ─────────────
# The dual-mode contract used across django-fusion
# (``RoutableComponent.get_fusion_render_first()`` / ``FusionDualModeMixin``
# read ``FUSION_RENDER_FIRST``):
#
#   True  → "fusion render first" — Django serves finished server-rendered
#           HTML as the source of truth (SEO friendly, no client render).
#   False → "data APIs" — the client (Astro build) renders from /apis/* JSON.
#
# The same flag is surfaced on /apis/assets/ as ``fusion_render_first`` and
# (with ``render_first_gates_assets``) decides whether webpack/skeleton
# bundles are served — one variable checks both render mode and asset loading.
# Override per request with the ``X-Fusion-Render-First: true|false`` header.
# Env: FUSION_RENDER_FIRST=1|0
FUSION_RENDER_FIRST = os.environ.get("FUSION_RENDER_FIRST", "0") == "1"

# ── Task Center (website-record contract) ──────────────────────────
# The shared worker writes django_fusion's BackgroundTaskLog; the authenticated
# /tasks/ page mirrors it into apps.tasks.TaskExecution filtered by this site.
FUSION_TASK_SITE_NAME = os.environ.get("FUSION_TASK_SITE_NAME", "structa-main")
FUSION_TASK_EXECUTION_MODEL = os.environ.get("FUSION_TASK_EXECUTION_MODEL", "tasks.TaskExecution")
FUSION_TASK_MODULES = [
    "plugins.workers.email_tasks",
    "plugins.workers.legacy_email_tasks",
    "plugins.workers.content_tasks",
]

# ── Logging ──────────────────────────────────────────────────────────
# Durable console log with the standard Django noise filtered out. The
# application layers (APIs, views, workers) already use named loggers
# (``logger = logging.getLogger(__name__)``); this keeps them queryable and
# adds the auth/profile audit trail the operator needs without extra plumbing.
import logging as _logging  # noqa: E402

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "plain": {
            "format": "%(asctime)s %(levelname)s %(name)s %(message)s",
            "datefmt": "%Y-%m-%dT%H:%M:%S%z",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "plain",
        },
    },
    "loggers": {
        "django": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "django.server": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "django.request": {"handlers": ["console"], "level": "WARNING", "propagate": True},
        "django_fusion": {"handlers": ["console"], "level": "INFO", "propagate": True},
        "apps": {"handlers": ["console"], "level": "INFO", "propagate": True},
        "plugins": {"handlers": ["console"], "level": "INFO", "propagate": True},
        "core": {"handlers": ["console"], "level": "INFO", "propagate": True},
        "wsgi": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "gunicorn.error": {"handlers": ["console"], "level": "INFO", "propagate": True},
        "gunicorn.access": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "django_prometheus": {"handlers": ["console"], "level": "INFO", "propagate": True},
    },
    "root": {"handlers": ["console"], "level": "WARNING", "propagate": True},
}

# ── Django error handlers — Fusion HTML (works without JavaScript) ───────
# 404/500 render Fusion HTML templates so error pages work when the Inertia
# client is unavailable or JS is disabled.
handler404 = "apps.handlers.views.Error404View.as_view()"
handler500 = "apps.handlers.views.Error500View.as_view()"
