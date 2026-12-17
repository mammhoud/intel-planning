import os

# Force development profile so configs.settings picks up the right base
os.environ["SERVER_ENV"] = "development"
os.environ["DJANGO_SERVER_ENV"] = "development"
os.environ["WEBSITE"] = "operit-custom-platform"
os.environ["WEBSITE_NAME"] = "operit-custom-platform"

# Import ALL real settings (Wagtail, domain apps, middleware, etc.)
# pylint: disable=wildcard-import,unused-wildcard-import
from settings import *  # noqa: E402, F403

# ── Override database to in-memory SQLite ───────────────────────────────
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# ── Drop Wagtail contrib apps the test suite never uses ─────────────────
# Wagtail 8.0.1 ships a squashed wagtailcore initial migration alongside the
# legacy 0001/0002/0003 chain. The two both list each other as ancestors, which
# can produce a CircularDependencyError when the migration graph is built from a
# blank in-memory SQLite database. The test suite here exercises only the landing
# API, landing fragments, profile forms, course/lesson, and product APIs — none
# of which require wagtail.contrib.redirects, wagtail.contrib.forms, or
# wagtail.contrib.settings. Dropping those three contrib apps from the test
# INSTALLED_APPS keeps the production settings intact while letting the migration
# runner apply the canonical wagtailcore chain cleanly.
if "INSTALLED_APPS" in globals():
    # Keep ``wagtail.contrib.settings`` installed: it ships no migrations, and
    # dropping it removes the ``wagtailsettings_tags`` template library that
    # the shared meta/layout templates load. Only the two contrib apps with
    # conflicting migration chains are excluded.
    _excluded = frozenset({"wagtail.contrib.forms"})
    INSTALLED_APPS = tuple(app for app in INSTALLED_APPS if app not in _excluded)

# Use the canonical project URLconf explicitly. The shared settings resolve
# ``ROOT_URLCONF = "urls"`` through ``sys.path`` (backend/apps is importable),
# but pytest puts ``backend/tests`` on the path for its own module imports, so a
# bare ``"urls"`` would silently resolve to ``tests/urls.py`` and every route
# that only exists in ``apps/urls.py`` would 404. Tests that need the minimal
# surface still opt in with ``@override_settings(ROOT_URLCONF="tests.urls")``.
ROOT_URLCONF = "apps.urls"

# Test clients use plain HTTP and should exercise API responses directly,
# without production proxy HTTPS redirects.
DEBUG = True
SECURE_SSL_REDIRECT = False
SECURE_PROXY_SSL_HEADER = None