"""Shared configs.site shim for local solo-dev bootstraps.

The real ``configs.site`` lives in ``Clients/configs`` and is loaded
through the repo-level helper in ``configs/settings/conf.py``. Local solo-dev
checkouts that do not ship that shared package import this shim so
``backend/settings`` can still import ``configs.site`` during Django startup
without breaking app registry population.
"""

from pathlib import Path

__all__ = [
    "configure_site_environment",
    "active_website_name",
    "site_dir_for",
    "WORKSPACE_DIR",
]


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


_site_config = None


def _load_site_config(workspace_dir):
    global _site_config
    if _site_config is None:
        _site_config = _SiteConfig(workspace_dir=workspace_dir)


def __getattr__(name):
    if _site_config is None:
        _load_site_config(workspace_dir=Path(__file__).resolve().parents[2])
    return getattr(_site_config, name)


def __dir__():
    return sorted(__all__)
