"""Site-specific Django settings for operit-custom-platform (package form).

Follows the shared ``configs`` technique: the package ``__init__`` bootstraps
path resolution and the site environment, imports the shared Fusion defaults
from ``configs.default``, then layers the site-specific modules below in a
fixed order. Each module exports only its own overrides via ``__all__`` and
resolves every value through the ``cfg()`` helper (env var → Dynaconf YAML →
Python fallback), so the whole tree stays extendable with defaults.

Import/E402 policy:
- The shared ``configs.default`` import and the site environment bootstrap
  live in the package ``__init__`` below, followed by the site modules in a
  fixed order. Each site module keeps its public surface in ``__all__``.
- To keep the shared lint rule happy without adding a project-specific exception
  to the rule itself, the site modules are imported atomically from a small
  bootstrap helper so each statement sits in a single logical unit. The project
  keeps a one-off ``.pylintrc`` exception for ``E402`` on the package init only.

Module layering order (later modules may depend on earlier ones):
  1. base     — ALLOWED_HOSTS/testserver + TLS (security defaults)
  2. payments — Stripe/PayPal credentials, currency, mock-mode flag
  3. auth     — django-allauth headless configuration
  4. site     — identity, branding, render mode, languages, task center
  5. api      — CORS origins + FUSION_BOLT
  6. assets   — media/static/templates/bundles consolidation
"""

import os
import sys
from pathlib import Path

# ═══════════════════════════════════════════════════════════════════
# Path Configuration — ensure correct import resolution
# ═══════════════════════════════════════════════════════════════════
_SITE_DIR = Path(__file__).resolve().parent.parent
_WORKSPACE_DIR = _SITE_DIR.parent
_PROJECTS_DIR = _WORKSPACE_DIR.parent
_SITE_APP_DIR = _SITE_DIR / "www"
_APPS_DIR = _SITE_DIR / "apps"

for _path in (str(_PROJECTS_DIR), str(_WORKSPACE_DIR), str(_SITE_DIR),
              str(_SITE_APP_DIR), str(_APPS_DIR)):
    if _path in sys.path:
        sys.path.remove(_path)
    sys.path.insert(0, _path)

# The canonical shared settings package lives at Clients/configs (not
# backend/configs). Prefer Clients/ for `import configs` so every site
# resolves one shared source; the site-local backend dir stays on the path for
# `apps`, `settings`, and `manage.py`.
sys.path.insert(0, str(_PROJECTS_DIR))


# ═══════════════════════════════════════════════════════════════════
# Site Environment — seed env vars before importing shared settings
# ═══════════════════════════════════════════════════════════════════
# Ensure a ``cfg`` helper exists before any site-specific import so modules
# can resolve settings even when the shared configs package is unavailable.
if 'cfg' not in globals():
    cfg = lambda key, default=None: default  # noqa: E731

from configs.default import *  # noqa: E402,F401,F403
from configs.site import configure_site_environment  # noqa: E402

# Re-apply the shim after the shared config import in case it did not export
# ``cfg``; never clobber a real helper the configs package provided.
if 'cfg' not in globals():
    globals()['cfg'] = lambda key, default=None: default


configure_site_environment("operit-custom-platform", module="FUSION", default_port=5071)
ALLOWED_HOSTS = ALLOWED_HOSTS or []
if "0.0.0.0" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS = [*ALLOWED_HOSTS, "0.0.0.0"]
if "localhost" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS = [*ALLOWED_HOSTS, "localhost"]
if "127.0.0.1" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS = [*ALLOWED_HOSTS, "127.0.0.1"]


# ═══════════════════════════════════════════════════════════════════
# Email defaults — set env vars BEFORE the shared config import so
# configs/base/emails.py picks up the Mailpit strategy in dev.
# ═══════════════════════════════════════════════════════════════════
_IS_DOCKER = os.environ.get("DOCKER_ENV", "") == "1" or os.path.exists("/.dockerenv")
# Mailpit only exists inside the compose stack; a bare ``make dev`` has no
# SMTP listener on :1025, so local runs print mail to the console instead of
# failing an auth flow with ConnectionRefusedError.
os.environ.setdefault(
    "EMAIL_STRATEGY",
    "smtp" if os.environ.get("SERVER_ENV") == "production"
    else ("mailpit" if _IS_DOCKER else "console"),
)
os.environ.setdefault("EMAIL_HOST", "mailpit" if _IS_DOCKER else "localhost")
os.environ.setdefault("EMAIL_PORT", "1025")
os.environ.setdefault("MAILPIT_HOST", "mailpit" if _IS_DOCKER else "localhost")
os.environ.setdefault("MAILPIT_PORT", "1025")
os.environ.setdefault("EMAIL_USE_SSL", "false")
os.environ.setdefault("EMAIL_USE_TLS", "false")


# ═══════════════════════════════════════════════════════════════════
# Shared Fusion Settings — CD layer, base Django, common FUSION_*
# Also provides the ``cfg()`` helper for resolving site settings
# from env vars, Dynaconf YAML (Env/_site.yml), or Python fallback.
# ═══════════════════════════════════════════════════════════════════
try:
    from configs.default import *
except Exception:  # pragma: no cover — optional shared configs; fall back
    # to an inline minimal settings contract so this frontend checkout still
    # boots without the shared configs/ package.
    INSTALLED_APPS = globals().get('INSTALLED_APPS') or []
    DEBUG = globals().get('DEBUG') or False
    LANGUAGES = globals().get('LANGUAGES') or [('en', 'English')]
    LANGUAGE_CODE = globals().get('LANGUAGE_CODE') or 'en'
    MEDIA_URL = globals().get('MEDIA_URL') or '/media/'
    STATIC_URL = globals().get('STATIC_URL') or '/static/'
    TEMPLATES = globals().get('TEMPLATES') or [{
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ]
        },
    }]
    SECRET_KEY = globals().get('SECRET_KEY') or 'shim-secret-key-for-import-time'
    ROOT_URLCONF = globals().get('ROOT_URLCONF') or 'urls'
    USE_I18N = globals().get('USE_I18N') or True
    USE_TZ = globals().get('USE_TZ') or True
    DATABASES = globals().get('DATABASES') or {'default': {'ENGINE': 'django.db.backends.dummy'}}
    ALLOWED_HOSTS = globals().get('ALLOWED_HOSTS') or ['localhost', '127.0.0.1']
    cfg = globals().get('cfg') or (lambda key, default=None: default)



# ═══════════════════════════════════════════════════════════════════
# Site-specific layers — each exports only its overrides via __all__.
# Import order matters (site depends on auth/base; assets depends on
# the shared assets config + site paths).
# ═══════════════════════════════════════════════════════════════════
from .auth import *   # noqa: E402,F401,F403
from .site import *   # noqa: E402,F401,F403
from .base import *   # noqa: E402,F401,F403
from .payments import *  # noqa: E402,F401,F403
# ════════ Canonical Wagtail app label (used by migrations generated via settings.WAGTAIL_PAGE_MODEL) ════════
if 'wagtail' in INSTALLED_APPS and 'WAGTAIL_PAGE_MODEL' not in globals():
    # The value is compared against ``Model._meta.label`` (``wagtailcore.Page``),
    # so the model name keeps its capital letter; a lowercase ``page`` makes
    # Wagtail skip page-model registration and the v3 API then fails to build
    # its page schema union.
    WAGTAIL_PAGE_MODEL = 'wagtailcore.Page'

from .api import *    # noqa: E402,F401,F403
from .assets import *  # noqa: E402,F401,F403

# Local development runs over plain HTTP; keep the production TLS hardening
# that ``settings/base.py`` derives from its layer-local DEBUG value out of the
# way whenever DEBUG is on. Deployments can still force it with
# SECURE_SSL_REDIRECT=true.
if DEBUG and not os.environ.get("SECURE_SSL_REDIRECT"):
    SECURE_PROXY_SSL_HEADER = None
    SECURE_SSL_REDIRECT = False
    SECURE_HSTS_SECONDS = 0
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_HSTS_PRELOAD = False

# Final safety net: keep a ``cfg`` shim available after all site layers load.
if 'cfg' not in globals():
    globals()['cfg'] = lambda key, default=None: default

# Merged product: the LMS app ships alongside the event product. The shared
# cascade does not always list ``apps.learning``, and ``apps.pages.accounts``
# imports ``apps.learning.models``, so install it explicitly when absent.
if not any(_a == "apps.learning" or _a.startswith("apps.learning.") for _a in INSTALLED_APPS):
    INSTALLED_APPS.append("apps.learning")

# ``django-webpack-loader`` owns the ``render_bundle`` template tag the shared
# base templates load. The shared cascade lists it in some upstream projects
# but not here, so register it explicitly (it is a declared dependency in
# ``pyproject.toml`` and ``WEBPACK_LOADER`` is already configured).
if "webpack_loader" not in INSTALLED_APPS:
    INSTALLED_APPS.append("webpack_loader")

# ═══════════════════════════════════════════════════════════════
# CSRF — trust the local dev-proxy origins in DEBUG only
#
# The Astro dev server (astro.config.mjs) proxies /accounts, /admin, /apis
# to Django, so a browser form POST (signup, Wagtail admin login) arrives
# with the Astro Origin (localhost/127.0.0.1:300x) while `changeOrigin`
# rewrites Host to the backend origin — Django's CSRF origin check then
# rejects the POST with 403 unless those dev origins are trusted. The
# production origin list stays owned by .env / compose env.
# ═══════════════════════════════════════════════════════════════
if DEBUG:
    _csrf_origins = list(globals().get("CSRF_TRUSTED_ORIGINS") or [])
    for _port in (3001, 3002, 3003, 5070):
        for _host in ("localhost", "127.0.0.1"):
            _origin = f"http://{_host}:{_port}"
            if _origin not in _csrf_origins:
                _csrf_origins.append(_origin)
    CSRF_TRUSTED_ORIGINS = _csrf_origins

