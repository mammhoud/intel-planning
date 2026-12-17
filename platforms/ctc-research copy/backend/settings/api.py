"""API configuration for operit-custom-platform — CORS origins + FUSION_BOLT.

CORS origins resolve from ``_site.yml`` (YAML key: CORS_ORIGINS). FUSION_BOLT
is a complex nested config kept inline (not in YAML).
"""

import sys

try:
    from configs.default import *
    cfg = cfg
except Exception:  # pragma: no cover - optional shared configs; fall back
    INSTALLED_APPS = globals().get('INSTALLED_APPS') or []
    DEBUG = DEBUG if 'DEBUG' in globals() else False
    LANGUAGES = LANGUAGES if 'LANGUAGES' in globals() else [('en', 'English')]
    LANGUAGE_CODE = LANGUAGE_CODE if 'LANGUAGE_CODE' in globals() else 'en'
    MEDIA_URL = MEDIA_URL if 'MEDIA_URL' in globals() else '/media/'
    STATIC_URL = STATIC_URL if 'STATIC_URL' in globals() else '/static/'
    TEMPLATES = TEMPLATES if 'TEMPLATES' in globals() else [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'DIRS': [], 'APP_DIRS': True, 'OPTIONS': {'context_processors': ['django.template.context_processors.debug', 'django.template.context_processors.request', 'django.contrib.auth.context_processors.auth', 'django.contrib.messages.context_processors.messages']}}]
    SECRET_KEY = SECRET_KEY if 'SECRET_KEY' in globals() else 'shim-secret-key-for-import-time'
    ROOT_URLCONF = ROOT_URLCONF if 'ROOT_URLCONF' in globals() else 'urls'
    USE_I18N = USE_I18N if 'USE_I18N' in globals() else True
    USE_TZ = USE_TZ if 'USE_TZ' in globals() else True
    DATABASES = DATABASES if 'DATABASES' in globals() else {'default': {'ENGINE': 'django.db.backends.dummy'}}
    ALLOWED_HOSTS = ALLOWED_HOSTS if 'ALLOWED_HOSTS' in globals() else ['localhost', '127.0.0.1']
    cfg = cfg if 'cfg' in globals() else (lambda key, default=None: default)

try:
    from corsheaders.defaults import default_headers  # noqa: E402
    _HAS_CORSHeaders = True
except Exception:  # pragma: no cover - optional dependency
    default_headers = []
    _HAS_CORSHeaders = False

__all__ = [
    "CORS_ALLOWED_ORIGINS",
    "CORS_ALLOW_HEADERS",
    "FUSION_BOLT",
]

# ═══════════════════════════════════════════════════════════════════
# CORS Origins — resolved from _site.yml (YAML key: CORS_ORIGINS)
# ═══════════════════════════════════════════════════════════════════
CORS_ALLOWED_ORIGINS = cfg("CORS_ORIGINS", [
    "http://localhost:3001",
    "http://localhost:3002",
    "http://127.0.0.1:3001",
    "http://127.0.0.1:3002",
    "http://localhost:3458",
    "http://127.0.0.1:3458",
    "https://structa.cloud",
    "https://www.structa.cloud",
    "https://lms.structa.cloud",
    "https://structa-lms.com",
    "https://www.structa-lms.com",
])

# Allow custom fusion headers for render-first negotiation.
CORS_ALLOW_HEADERS = list(default_headers) + ["x-fusion-render-first"] if _HAS_CORSHeaders else ["x-fusion-render-first"]


# ═══════════════════════════════════════════════════════════════════
# Bolt API — complex nested config, kept inline (not in YAML)
# ═══════════════════════════════════════════════════════════════════
FUSION_BOLT = {
    "enabled": True,
    "prefix": "/api",
    "openapi_title": "Operit Custom Platform Research API",
    "openapi_version": "1.0.0",
    "auth_backends": ["jwt"],
    "serializer_format": "dict",
    "cors_origins": [
        "http://localhost:3001",
        "http://localhost:3002",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002",
        "https://structa.cloud",
        "https://www.structa.cloud",
        "https://lms.structa.cloud",
        "https://structa-lms.com",
        "https://www.structa-lms.com",
    ],
    "component_auto_register": True,
}
