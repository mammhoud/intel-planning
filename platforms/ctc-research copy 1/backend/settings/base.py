"""Base security defaults for operit-custom-platform.

Extends the shared ``configs.default`` security layer with the site-specific
ALLOWED_HOSTS/testserver entry and production TLS hardening (Traefik
terminates TLS; Django trusts the forwarded scheme and keeps health probes on
plain HTTP).
"""

import os
import sys
from pathlib import Path

try:
    from configs.default import *
    cfg = cfg
except Exception:  # pragma: no cover - optional shared configs; already shimmed above
    INSTALLED_APPS = getattr(sys.modules.get(__name__, None), 'INSTALLED_APPS', None) or []
    DEBUG = DEBUG if 'DEBUG' in globals() else False
    LANGUAGES = LANGUAGES if 'LANGUAGES' in globals() else [('en', 'English')]
    LANGUAGE_CODE = LANGUAGE_CODE if 'LANGUAGE_CODE' in globals() else 'en'
    MEDIA_URL = MEDIA_URL if 'MEDIA_URL' in globals() else '/media/'
    STATIC_URL = STATIC_URL if 'STATIC_URL' in globals() else '/static/'
    TEMPLATES = TEMPLATES if 'TEMPLATES' in globals() else [{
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
    SECRET_KEY = SECRET_KEY if 'SECRET_KEY' in globals() else 'shim-secret-key-for-import-time'
    ROOT_URLCONF = ROOT_URLCONF if 'ROOT_URLCONF' in globals() else 'urls'
    USE_I18N = USE_I18N if 'USE_I18N' in globals() else True
    USE_TZ = USE_TZ if 'USE_TZ' in globals() else True
    DATABASES = DATABASES if 'DATABASES' in globals() else {'default': {'ENGINE': 'django.db.backends.dummy'}}
    ALLOWED_HOSTS = ALLOWED_HOSTS if 'ALLOWED_HOSTS' in globals() else ['localhost', '127.0.0.1']
    cfg = cfg if 'cfg' in globals() else (lambda key, default=None: default)


def _app_registered(entry: str) -> bool:
    """True when *entry* or one of its ``.apps.<Config>`` forms is installed.

    The shared ``configs.default`` layer registers the local apps by their
    explicit ``AppConfig`` path (``apps.content.apps.ContentConfig``), while
    this layer lists the short module path (``apps.content``). Comparing
    strings alone would register both and Django would then abort on the
    duplicate ``lms`` label.
    """
    for installed in INSTALLED_APPS:
        if (
            installed == entry
            or installed.startswith(entry + ".")
            or entry.startswith(installed + ".")
        ):
            return True
    return False


for _app in (
    "apps.core",
    "apps.auth",
    "apps.tasks",
    "apps.research",
    "apps.domain",
    "apps.payments",
    "apps.content",
    "apps.handlers",
    "apps.frontend",
    "apps.components",
    "apps.assets",
    "apps.pages.accounts",
    "apps.pages.blog",
    "apps.pages.branding",
    "apps.pages.products",
    "apps.pages.profile",
    "apps.pages.pages",
    "apps.pages.events",
):
    if not _app_registered(_app):
        INSTALLED_APPS.append(_app)

# ``apps.pages`` shares its label with ``apps.content`` in this checkout; keep
# only the canonical page app registered under a unique label.
if "apps.pages" in INSTALLED_APPS:
    INSTALLED_APPS.remove("apps.pages")

ALLOWED_HOSTS = getattr(globals(), 'ALLOWED_HOSTS', None) or ["localhost", "127.0.0.1", "0.0.0.0"]
DEBUG = getattr(globals(), 'DEBUG', False)

# Local SQLite database — Operit Custom Platform Research is a standalone site, so its dev
# database lives beside ``manage.py`` instead of the shared Clients database
# the configs cascade defaults to. Postgres deployments are untouched, and
# ``CTC_DB_PATH`` can point the SQLite file somewhere else.
if DATABASES.get("default", {}).get("ENGINE") == "django.db.backends.sqlite3":
    DATABASES["default"] = {
        **DATABASES["default"],
        "NAME": os.environ.get(
            "CTC_DB_PATH",
            str(Path(__file__).resolve().parent.parent / "dev_db.sqlite3"),
        ),
    }

__all__ = [
    "ALLOWED_HOSTS",
    "DATABASES",
    "SECURE_PROXY_SSL_HEADER",
    "SECURE_SSL_REDIRECT",
    "SECURE_REDIRECT_EXEMPT",
    "SECURE_HSTS_SECONDS",
    "SECURE_HSTS_INCLUDE_SUBDOMAINS",
    "SECURE_HSTS_PRELOAD",
]

# ═══════════════════════════════════════════════════════════════════
# ALLOWED_HOSTS — the Django test client connects as ``testserver``
# ═══════════════════════════════════════════════════════════════════
if "testserver" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS = [*ALLOWED_HOSTS, "testserver"]

# TLS terminates at Traefik in production. Tell Django which forwarded scheme
# is authoritative, enforce HTTPS for normal requests, and keep the internal
# container health probes reachable over plain HTTP. Names are defined
# unconditionally (so ``__all__`` exports stay stable); the production values
# only apply when DEBUG is off.
SECURE_PROXY_SSL_HEADER = None
SECURE_SSL_REDIRECT = False
SECURE_REDIRECT_EXEMPT = ()
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SECURE_REDIRECT_EXEMPT = (r"^health/$", r"^assets/health/$")
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# ── APPEND_SLASH — kept at the Django default (True).
#
#    Note: the allauth headless URL patterns (e.g. /api/auth/browser/v1/auth/login)
#    are registered WITHOUT trailing slashes, and CommonMiddleware only appends
#    a slash when the slash-less URL does not match. Exact headless requests
#    therefore resolve directly with no redirect (verified in tests); disabling
#    APPEND_SLASH here would turn the public /api/* 301 redirects into 404s.
