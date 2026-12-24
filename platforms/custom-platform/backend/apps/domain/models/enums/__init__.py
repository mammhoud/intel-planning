"""Vendored enum models (ceptor-ai legacy) — intentionally import-inert.

``activities`` / ``statuses`` define Django models (``ActivityType``,
``StatusChoice``, ``DerivedStatus``) that have **no migrations** in this
project, and nothing in the workspace imports this package (verified by
workspace-wide sweep — the only ``enums`` hits are unrelated site-packages).

unittest discovery imports every package directory it walks (a directory
with ``__init__.py`` is imported to probe for ``load_tests``), so
re-exporting those modules here would register models the test database
has no tables for — any ``User.delete()`` collector would then fail with
``no such table: shared_activitytype`` (and siblings). Do not re-add the
re-exports; import the modules explicitly only if they are ever used.
"""