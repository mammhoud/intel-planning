"""Asset consolidation for operit-custom-platform — media, static, templates, bundles.

All templates, static, media, and styles live under the workspace-level
assets/ directory. Media is served from the monorepo-shared media tree,
project-named (``assets/media/operit-custom-platform``) so the shared Nginx
proxy maps structa.cloud → /var/www/media/operit-custom-platform. The runtime
container overrides MEDIA_ROOT via the MEDIA_ROOT env var (/app/media).
"""

import os
from pathlib import Path

try:
    from configs.default import *
    cfg = cfg
except Exception:  # pragma: no cover - optional shared configs; fall back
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
    "MEDIA_ROOT",
    "STATIC_ROOT",
    "CTC_MEDIA_SOURCE_DIR",
    "CTC_MEDIA_CONTENT_DIR",
    "CTC_MEDIA_DUMP_IMAGE_DIR",
    "CTC_MEDIA_MANIFEST_PATH",
    "CTC_MEDIA_CONTENT_URL",
    "STATICFILES_FINDERS",
]

_SITE_DIR = Path(__file__).resolve().parent.parent
_WORKSPACE_DIR = _SITE_DIR.parent
_PROJECTS_DIR = _WORKSPACE_DIR.parent
# Monorepo shared assets root — repo root (parent of Clients/). The
# canonical operit-custom-platform media tree lives at assets/media/operit-custom-platform.
_PROJECTS_ROOT = _WORKSPACE_DIR.parent.parent

_TEMPLATES = globals().get("TEMPLATES") or []
if _TEMPLATES:
    _TEMPLATES_DIRS = _TEMPLATES[0].setdefault("DIRS", [])
else:
    _TEMPLATES_DIRS = []

# ═══════════════════════════════════════════════════════════════════
# Templates — ensure the consolidated assets/templates/ is in DIRS.
# The shared configs already include this path via BASE_DIR.parent, but
# we add it explicitly so it takes priority over scattered app dirs.
# ═══════════════════════════════════════════════════════════════════
_ASSETS_TEMPLATES = _WORKSPACE_DIR / "assets" / "templates"
if str(_ASSETS_TEMPLATES) not in [str(d) for d in _TEMPLATES_DIRS]:
    _TEMPLATES_DIRS.insert(0, str(_ASSETS_TEMPLATES))

# Sub-paths that app templates were scattered across — now under assets/templates/.
for _sub in ("blog", "lms", "profile", "products", "pages", "accounts",
             "blocks", "emails", "events", "layout", "plugins"):
    _sub_path = _ASSETS_TEMPLATES / _sub
    if _sub_path.exists() and str(_sub_path) not in [str(d) for d in _TEMPLATES_DIRS]:
        _TEMPLATES_DIRS.append(str(_sub_path))

# ═══════════════════════════════════════════════════════════════════
# Auth templates — the accounts app ships the project's own account/ and
# registration/ trees. They sit behind allauth in the app-directory loader
# (allauth is listed first in INSTALLED_APPS), so register the app templates
# as an explicit DIRS entry: DIRS are searched before any app directory, and
# appending (not prepending) leaves assets/templates/ first for shared names.
# ═══════════════════════════════════════════════════════════════════
_ACCOUNTS_TEMPLATES = _SITE_DIR / "apps" / "pages" / "accounts" / "templates"
if _ACCOUNTS_TEMPLATES.exists() and str(_ACCOUNTS_TEMPLATES) not in [str(d) for d in _TEMPLATES_DIRS]:
    _TEMPLATES_DIRS.append(str(_ACCOUNTS_TEMPLATES))

# ═══════════════════════════════════════════════════════════════════
# Page templates — the site keeps its Wagtail page templates under
# backend/templates/ (base_page.html, events/) and backend/apps/templates/
# (home/main.html, about/main.html, ...). Those roots sit above the app
# directories that APP_DIRS already scans, so register them explicitly. They
# go after the consolidated assets/templates tree so its overrides still win.
# ═══════════════════════════════════════════════════════════════════
for _page_root in (_SITE_DIR / "templates", _SITE_DIR / "apps" / "templates"):
    if _page_root.exists() and str(_page_root) not in [str(d) for d in _TEMPLATES_DIRS]:
        _TEMPLATES_DIRS.append(str(_page_root))

# ═══════════════════════════════════════════════════════════════════
# Media — serve from the monorepo-shared media tree, project-named so the
# shared Nginx proxy can map structa.cloud → /var/www/media/operit-custom-platform
# (see application/tools/docker-compose.assets.yml + nginx/assets.conf.template).
# The runtime container overrides this via the MEDIA_ROOT env var (/app/media).
# ═══════════════════════════════════════════════════════════════════
MEDIA_ROOT = os.environ.get(
    "MEDIA_ROOT", str(_PROJECTS_ROOT / "assets" / "media" / "operit-custom-platform")
)

# Static collection target — keep it inside this project so ``collectstatic``
# never writes into another (legacy) product tree.
STATIC_ROOT = os.environ.get(
    "STATIC_ROOT", str(_WORKSPACE_DIR / "assets" / "staticfiles")
)

# CTC archive/media pack. The attached backup is kept under the same
# project-named shared media root; ``prepare_ctc_media`` creates a clean
# ``ctc-content/`` website copy and dump-compatible ``original_images/``
# aliases without loading or mutating database data.
_CTC_MEDIA_ROOT = Path(MEDIA_ROOT)
CTC_MEDIA_SOURCE_DIR = Path(os.environ.get("CTC_MEDIA_SOURCE_DIR", str(_CTC_MEDIA_ROOT / "media")))
CTC_MEDIA_CONTENT_DIR = Path(os.environ.get("CTC_MEDIA_CONTENT_DIR", str(_CTC_MEDIA_ROOT / "ctc-content")))
CTC_MEDIA_DUMP_IMAGE_DIR = Path(os.environ.get("CTC_MEDIA_DUMP_IMAGE_DIR", str(_CTC_MEDIA_ROOT / "original_images")))
CTC_MEDIA_MANIFEST_PATH = Path(os.environ.get(
    "CTC_MEDIA_MANIFEST_PATH",
    str(_SITE_DIR / "assets" / "fixtures" / "operit-custom-platform-research-media.json"),
))
CTC_MEDIA_CONTENT_URL = os.environ.get("CTC_MEDIA_CONTENT_URL", f"{MEDIA_URL}ctc-content/")

# ═══════════════════════════════════════════════════════════════════
# Bundles — webpack writes to the site-local assets/bundles/operit-custom-platform/ dir
# (mounted at /app/assets/bundles/operit-custom-platform in the container). Register it
# under the bundles/operit-custom-platform/ URL namespace so collectstatic copies it into
# STATIC_ROOT and the shared proxy serves it at /static/bundles/operit-custom-platform/
# (nginx location already aliases that path).
# ═══════════════════════════════════════════════════════════════════
_SHARED_BUNDLES = _WORKSPACE_DIR / "assets" / "bundles" / "operit-custom-platform"
if _SHARED_BUNDLES.exists() and "STATICFILES_DIRS" in dir():
    # The runtime site root is /app/operit-custom-platform, while the shared asset tree is
    # mounted at /app/assets. Keep the webpack manifest and URL namespace
    # aligned with the actual shared bundle directory.
    SITE_BUNDLES_DIR = _SHARED_BUNDLES
    _bundle_entry = ("bundles/operit-custom-platform", str(_SHARED_BUNDLES))
    if _bundle_entry not in STATICFILES_DIRS:
        STATICFILES_DIRS.append(_bundle_entry)
    if "WEBPACK_LOADER" in dir():
        _webpack_default = WEBPACK_LOADER.setdefault("DEFAULT", {})
        _webpack_default["BUNDLE_DIR_NAME"] = "bundles/operit-custom-platform/"
        _webpack_default["STATS_FILE"] = str(_SHARED_BUNDLES / "bundles.json")
        if (_SHARED_BUNDLES / "bundles.json").is_file():
            _webpack_default["LOADER_CLASS"] = "webpack_loader.loader.WebpackLoader"
    if "FUSION_PIPELINE" in dir():
        FUSION_PIPELINE["webpack"].update(
            stats_file=str(_SHARED_BUNDLES / "bundles.json"),
            bundle_dir="bundles/operit-custom-platform/",
        )

# ═══════════════════════════════════════════════════════════════════
# Static — ensure workspace-level assets/static is in STATICFILES_DIRS.
# Use the CTC finder so Unfold's intentional admin overrides do not produce
# duplicate-destination warnings during collectstatic.
# ═══════════════════════════════════════════════════════════════════
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "apps.core.staticfiles.CtcAppDirectoriesFinder",
]
_ASSETS_STATIC = _WORKSPACE_DIR / "assets" / "static"
if _ASSETS_STATIC.exists() and "STATICFILES_DIRS" in dir():
    # Mount the site-local assets at the root namespace (/static/...) so the
    # fusion bundles (css/fusion.css, js/app.js) resolve from this site's own
    # assets/static/ — same convention as structa-landing. The shared configs
    # also register this same directory under a ``site/operit-custom-platform/`` namespace;
    # drop that alias because FileSystemFinder keys storages by root path, so a
    # second entry for the same dir overwrites the root prefix and makes every
    # file collect twice (the ``site/operit-custom-platform/...`` collectstatic duplicates).
    _root_entry = str(_ASSETS_STATIC)
    STATICFILES_DIRS[:] = [
        d for d in STATICFILES_DIRS
        if not (isinstance(d, tuple) and str(d[1]) == _root_entry)
    ]
    if _root_entry not in STATICFILES_DIRS:
        STATICFILES_DIRS.insert(0, _root_entry)

# FUSION_PIPELINE: point component manifest at the workspace static root.
if "FUSION_PIPELINE" in dir() and "components" in FUSION_PIPELINE:
    FUSION_PIPELINE["components"]["manifest_path"] = str(
        _ASSETS_STATIC / "components" / "manifest.json"
    )

# Legacy duplicate styles dir: remove assets/styles/ from STATICFILES_DIRS
# (content was merged into assets/static/styles/).
if "STATICFILES_DIRS" in dir():
    _styles_dup = _WORKSPACE_DIR / "assets" / "styles"
    STATICFILES_DIRS[:] = [
        d for d in STATICFILES_DIRS
        if not (isinstance(d, tuple) and str(d[1]) == str(_styles_dup))
    ]

# ═══════════════════════════════════════════════════════════════════
# Component templates — the flat single-file tree under ``apps/components/``
# (contact.sections.field, contact.sections.method, blocks.partials.form_field,
# content.page_title, ...) only resolves when the apps root is a template dir,
# because django-fusion prefixes dotted names with ``components/``, ``partials/``
# or ``tags/`` when generating candidate names. Append it LAST so it never
# shadows the nested ``name/name.html`` trees already registered above.
# ═══════════════════════════════════════════════════════════════════
_APPS_TEMPLATE_ROOT = _SITE_DIR / "apps"
if str(_APPS_TEMPLATE_ROOT) not in [str(d) for d in _TEMPLATES_DIRS]:
    _TEMPLATES_DIRS.append(str(_APPS_TEMPLATE_ROOT))
