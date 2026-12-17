"""Accounts tag models — unrecoverable, explicit failure module.

``BlogTag``/``BlogTagCategory``/``PersonTag``/``PersonTagCategory`` lived in
the accounts app; neither source nor migrations for them survive in this
checkout, so they cannot be reconstructed. Importing any of them raises a
clear ``ImportError`` instead of failing obscurely at the admin/URL layer.
"""

_MISSING = (
    "accounts tag models (BlogTag, BlogTagCategory, PersonTag, PersonTagCategory) "
    "cannot be reconstructed: the accounts app has no migrations or source in "
    "this checkout. Restore them from the original repository."
)

_MISSING_NAMES = {"BlogTag", "BlogTagCategory", "PersonTag", "PersonTagCategory"}


def __getattr__(name):
    if name in _MISSING_NAMES:
        raise ImportError(_MISSING)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
