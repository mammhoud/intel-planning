"""Shared configs shim for local solo-dev bootstraps.

The real ``configs`` package lives at ``Clients/configs`` and is
loaded through the repo-level helper in ``configs/settings/conf.py``. Local
solo-dev checkouts that do not ship that shared package import this shim so
``backend/settings`` can still import ``configs.default`` and ``configs.site``
during Django startup without breaking app registry population.
"""

from pathlib import Path

__all__ = []
__all__.append("default")
__all__.append("site")

_WORKSPACE_DIR = Path(__file__).resolve().parent.parent


class _DefaultConfig:
    """Minimal ``configs.default`` surface used by the shared shim path.

    The real implementation lives in ``Clients/configs`` and is loaded
    through the repo-level helper in ``configs/settings/conf.py``. Local solo-dev
    checkouts that do not ship that shared package import this shim so
    ``backend/settings`` can still import ``configs.default`` and ``configs.site``
    during Django startup without breaking app registry population.
    """

    __all__ = [
        "INSTALLED_APPS",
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
        "MEDIA_URL",
        "STATIC_URL",
    ]

    def __init__(self, shared):
        from django.conf import global_settings as _gs

        self.INSTALLED_APPS = list(getattr(_gs, "INSTALLED_APPS", []))
        self.cfg = lambda key, default=None: default
        self.USE_I18N = True
        self.USE_TZ = True
        self.SECRET_KEY = "shim-secret-key-for-import-time"
        self.ROOT_URLCONF = "urls"
        self.DEBUG = False
        self.ALLOWED_HOSTS = ["testserver"]
        self.LANGUAGE_CODE = "en"
        self.LANGUAGES = [("en", "English")]
        self.DATABASES = {"default": {"ENGINE": "django.db.backends.dummy"}}
        self.MEDIA_URL = "/media/"
        self.STATIC_URL = "/static/"


class _SiteConfig:
    """Minimal ``configs.site`` shim used by the shared shim path.

    The real implementation lives in ``Clients/configs`` and is
    loaded through the repo-level helper in ``configs/settings/conf.py``.
    Local solo-dev checkouts that do not ship that shared package import this
    shim so ``backend/settings`` can still import ``configs.site`` during
    Django startup without breaking app registry population.
    """

    __all__ = [
        "configure_site_environment",
        "active_website_name",
        "site_dir_for",
        "WORKSPACE_DIR",
    ]

    def __init__(self, workspace_dir):
        self.WORKSPACE_DIR = workspace_dir

        def _configure_site_environment(*args, **kwargs):
            pass

        def _active_website_name(website):
            return website or "shared"

        def _site_dir_for(website):
            return self.WORKSPACE_DIR

        self.configure_site_environment = _configure_site_environment
        self.active_website_name = _active_website_name
        self.site_dir_for = _site_dir_for


_default_config = None
_site_config = None


def _load_configs():
    """Eagerly load the shared configs shim for ``configs.default`` and
    ``configs.site``."""
    global _default_config, _site_config

    if _default_config is None:
        _default_config = _DefaultConfig(shared=None)

    if _site_config is None:
        _site_config = _SiteConfig(workspace_dir=_WORKSPACE_DIR)


def __getattr__(name):
    if name == "default":
        if _default_config is None:
            _load_configs()
        return _default_config

    if name == "site":
        if _site_config is None:
            _load_configs()
        return _site_config

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(__all__)
