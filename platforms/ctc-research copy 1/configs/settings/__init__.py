"""Settings helpers for the shared config cascade.

The workspace-root resolution lives in :mod:`configs.settings.conf`; import
that module (``from configs.settings import conf``) rather than duplicating
the path heuristics.
"""

from . import conf  # noqa: F401 — re-exported module

__all__ = ["conf"]
