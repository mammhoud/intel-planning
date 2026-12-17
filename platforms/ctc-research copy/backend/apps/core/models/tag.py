"""Core tag models — unrecoverable, explicit failure module.

The tag model definitions (BlogTag, BlogTagCategory, PersonTag,
PersonTagCategory) lived in a module that is missing from this checkout with
no migrations to reconstruct from. Importing any of them raises a clear
``ImportError``.
"""

_MISSING = (
    "core tag models (BlogTag, BlogTagCategory, PersonTag, PersonTagCategory) "
    "cannot be reconstructed: no source or migrations survive in this "
    "checkout. Restore them from the original repository."
)

_MISSING_NAMES = {"BlogTag", "BlogTagCategory", "PersonTag", "PersonTagCategory"}


def __getattr__(name):
    if name in _MISSING_NAMES:
        raise ImportError(_MISSING)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
