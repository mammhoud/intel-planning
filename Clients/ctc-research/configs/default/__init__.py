"""Shared configs.default shim for local solo-dev bootstraps.

The real ``configs.default`` lives at ``Clients/configs`` and is
loaded through the repo-level helper in ``configs/settings/conf.py``. Local
solo-dev checkouts that do not ship that shared package import this shim so
``backend/settings`` can still import ``configs.default`` during Django
startup without breaking app registry population.

The shim provides the same public surface the site settings layer relies on
(``__all__`` below): a working INSTALLED_APPS (Django core + allauth), a
TEMPLATES entry with context processors, core MIDDLEWARE, static/media paths,
and the FUSION_PIPELINE / WEBPACK_LOADER dicts ``settings/assets.py`` merges
into. Every value can still be overridden by the site modules layered on top.
"""

import os
from pathlib import Path

__all__ = [
    "BASE_DIR",
    "INSTALLED_APPS",
    "MIDDLEWARE",
    "TEMPLATES",
    "STATIC_URL",
    "STATIC_ROOT",
    "STATICFILES_DIRS",
    "MEDIA_URL",
    "FUSION_PIPELINE",
    "WEBPACK_LOADER",
    "DEFAULT_AUTO_FIELD",
    "SITE_ID",
    "cfg",
    "USE_I18N",
    "USE_TZ",
    "SECRET_KEY",
    "ROOT_URLCONF",
    "DEBUG",
    "ALLOWED_HOSTS",
    "LANGUAGE_CODE",
    "LANGUAGES",
    "DATABASES",
]

# ``configs/default/__init__.py`` → parents[2] is the workspace root that
# holds ``backend/``, ``frontend/``, ``assets/`` and this ``configs/`` package.
_WORKSPACE_DIR = Path(__file__).resolve().parents[2]
SITE_DIR = _WORKSPACE_DIR / "backend"


class _DefaultConfig:
    """Minimal ``configs.default`` surface used by the shared shim path.

    The real implementation lives at ``Clients/configs`` and is loaded
    through the repo-level helper in ``configs/settings/conf.py``. Local
    solo-dev checkouts that do not ship that shared package import this shim
    so ``backend/settings`` can still import ``configs.default`` during Django
    startup without breaking app registry population.
    """

    __all__ = __all__

    def __init__(self, shared):
        self.BASE_DIR = SITE_DIR
        # Django core + allauth (wagtail*, django_fusion, taggit and the
        # project apps are registered by the site settings layers).
        self.INSTALLED_APPS = [
            "django.contrib.admin",
            "django.contrib.auth",
            "django.contrib.contenttypes",
            "django.contrib.sessions",
            "django.contrib.messages",
            "django.contrib.staticfiles",
            "django.contrib.sites",
            "allauth",
            "allauth.account",
            "allauth.socialaccount",
        ]
        self.SITE_ID = 1
        self.MIDDLEWARE = [
            "corsheaders.middleware.CorsMiddleware",
            "django.contrib.sessions.middleware.SessionMiddleware",
            "django.middleware.locale.LocaleMiddleware",
            "django.middleware.common.CommonMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.contrib.auth.middleware.AuthenticationMiddleware",
            "django.contrib.messages.middleware.MessageMiddleware",
            "allauth.account.middleware.AccountMiddleware",
            "django.middleware.clickjacking.XFrameOptionsMiddleware",
            # Adds the security headers the site's TLS settings (settings/base.py)
            # configure — X-Content-Type-Options, HSTS, referrer policy, etc.
            "django.middleware.security.SecurityMiddleware",
            "wagtail.contrib.redirects.middleware.RedirectMiddleware",
        ]
        _templates_root = _WORKSPACE_DIR / "assets" / "templates"
        # Consolidated assets tree: the root plus the per-product sub-trees the
        # app templates were scattered across before consolidation.
        _template_dirs = [str(_templates_root)]
        for _sub in (
            "blog",
            "lms",
            "profile",
            "products",
            "pages",
            "accounts",
            "blocks",
            "emails",
            "events",
            "layout",
            "plugins",
        ):
            _sub_path = _templates_root / _sub
            if _sub_path.is_dir():
                _template_dirs.append(str(_sub_path))

        self.TEMPLATES = [
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": _template_dirs,
                "APP_DIRS": True,
                "OPTIONS": {
                    "context_processors": [
                        "django.template.context_processors.debug",
                        "django.template.context_processors.request",
                        "django.contrib.auth.context_processors.auth",
                        "django.contrib.messages.context_processors.messages",
                    ],
                    # django-fusion tags are builtins: templates use
                    # {% comp %} / {% fusion_layout %} without a load tag.
                    "builtins": [
                        "django_fusion.comp.templatetags.components",
                        "django_fusion.comp.tags.fusion_layout",
                    ],
                },
            }
        ]
        self.STATIC_URL = "/static/"
        self.STATIC_ROOT = str(_WORKSPACE_DIR / "assets" / "staticfiles")
        self.STATICFILES_DIRS = []
        self.MEDIA_URL = "/media/"
        self.FUSION_PIPELINE = {
            "webpack": {},
            "components": {},
        }
        self.WEBPACK_LOADER = {"DEFAULT": {}}
        self.DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
        self.cfg = lambda key, default=None: (
            os.environ.get(key) if os.environ.get(key) is not None else default
        )
        self.USE_I18N = True
        self.USE_TZ = True
        self.SECRET_KEY = "shim-secret-key-for-import-time"
        self.ROOT_URLCONF = "urls"
        self.DEBUG = False
        self.ALLOWED_HOSTS = ["testserver"]
        self.LANGUAGE_CODE = "en"
        self.LANGUAGES = [("en", "English")]
        self.DATABASES = {"default": {"ENGINE": "django.db.backends.dummy"}}


_default_config = None


def _load_default_config():
    global _default_config
    if _default_config is None:
        _default_config = _DefaultConfig(shared=None)


def __getattr__(name):
    if _default_config is None:
        _load_default_config()
    return getattr(_default_config, name)


def __dir__():
    return sorted(__all__)
