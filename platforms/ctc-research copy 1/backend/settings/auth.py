"""Auth configuration for operit-custom-platform (django-allauth headless API).

Structa-landing parity: the Alpine login modal (frontend + Django templates)
consumes the headless API at /api/auth/browser/v1/auth/*. Server-rendered
/accounts/* pages remain as fallback.
"""

try:  # Share the configs settings namespace so app registrations below
    from configs.default import *  # noqa: F401,F403  # ...land in the site settings.
except Exception:  # pragma: no cover - optional shared configs; shim already applied
    pass

INSTALLED_APPS = INSTALLED_APPS if 'INSTALLED_APPS' in globals() else []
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

__all__ = [
    "ACCOUNT_LOGIN_METHODS",
    "ACCOUNT_SIGNUP_FIELDS",
    "ACCOUNT_EMAIL_VERIFICATION",
    "ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION",
    "ACCOUNT_ADAPTER",
    "SOCIALACCOUNT_ADAPTER",
    "MFA_PASSKEY_LOGIN_ENABLED",
    "MFA_SUPPORTED_TYPES",
    "ACCOUNT_LOGIN_URL",
    "ACCOUNT_SIGNUP_URL",
    "ACCOUNT_EMAIL_URL",
]

if "allauth.headless" not in INSTALLED_APPS:
    INSTALLED_APPS.append("allauth.headless")
if "apps.tasks" not in INSTALLED_APPS:
    INSTALLED_APPS.append("apps.tasks")

ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]
ACCOUNT_EMAIL_VERIFICATION = cfg("ACCOUNT_EMAIL_VERIFICATION", "optional")
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
ACCOUNT_ADAPTER = "apps.auth.adapters.EvidaraAuthAdapter"
SOCIALACCOUNT_ADAPTER = "apps.auth.adapters.EvidaraSocialAccountAdapter"
MFA_PASSKEY_LOGIN_ENABLED = cfg("MFA_PASSKEY_LOGIN_ENABLED", True)
MFA_SUPPORTED_TYPES = ["recovery_codes", "totp", "webauthn"]
ACCOUNT_LOGIN_URL = "/accounts/login/"
ACCOUNT_SIGNUP_URL = "/accounts/signup/"
ACCOUNT_EMAIL_URL = "/accounts/email/"

# ── Wagtail (required in the same process that imports wagtail models) ──
# wagtail.contrib.settings backs SiteSettings models + {% wagtailsettings_tags %}
# used by the site/profile templates.
if "wagtail.contrib.settings" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.contrib.settings")

if "wagtail.contrib.forms" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.contrib.forms")
if "wagtail.contrib.redirects" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.contrib.redirects")
if "wagtail.embeds" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.embeds")
if "wagtail.sites" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.sites")
if "wagtail.users" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.users")
if "wagtail.snippets" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.snippets")
if "wagtail.documents" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.documents")
if "wagtail.images" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.images")
if "wagtail.search" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.search")
if "wagtail.admin" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail.admin")
# Unfold provides the admin theme and the template tag library that the
# profile/admin templates load ({% load unfold %}).
if "unfold" not in INSTALLED_APPS:
    INSTALLED_APPS.append("unfold")

if "wagtail" not in INSTALLED_APPS:
    INSTALLED_APPS.append("wagtail")

# ── Research module ────────────────────────────────────────
if "apps.research" not in INSTALLED_APPS:
    INSTALLED_APPS.append("apps.research")

# django-fusion is the shared framework layer used by this site's components,
# HTMX fragments, and bolt/routes. The consuming site keeps it registered so the
# framework's own models, template tags, and app hooks populate in the same
# process that imports wagtail and the project apps.
if "django_fusion" not in INSTALLED_APPS:
    INSTALLED_APPS.insert(0, "django_fusion")
if "taggit" not in INSTALLED_APPS:
    INSTALLED_APPS.append("taggit")

