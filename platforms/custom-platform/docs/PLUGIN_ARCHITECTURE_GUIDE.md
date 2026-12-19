# Plugin Architecture & Publishing Guide

> **Project:** Custom Platform (Operit POS/CRM)  
> **Version:** 2.0.0  
> **Audience:** Platform Engineers, DevOps, Product Teams

---

## Architecture Overview

The Custom Platform follows a **modular plugin architecture** where core infrastructure is separated from product plugins, enabling independent development, deployment, and scaling.

```
┌─────────────────────────────────────────────────────────────────┐
│                        Custom Platform                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    Core      │  │   Apps       │  │  Plugins     │          │
│  │ Infrastructure│  │  (Domain)    │  │  (Products)  │          │
│  ├──────────────┤  ├──────────────┤  ├──────────────┤          │
│  │ • Theme      │  │ • Auth       │  │ • Learning   │          │
│  │ • Permissions│  │ • Chat       │  │ • Ecommerce  │          │
│  │ • Catalogue  │  │ • Domain     │  │ • Blog       │          │
│  │ • Plugin Mgmt│  │ • Pages      │  │ • Portfolio  │          │
│  │ • Settings   │  │ • Events     │  │ • (Custom)   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1. Core Infrastructure (Immutable)

The **Core** layer provides shared infrastructure that all plugins depend on. It should rarely change and must maintain backward compatibility.

### 1.1 Core Components

| Module | Purpose | Stability |
|--------|---------|-----------|
| `core/theme.py` | Operit palette, tokens, Unfold colors | Stable |
| `core/permissions.py` | `can()`, `user_has_role()`, role hierarchy | Stable |
| `core/catalogue.py` | Plugin declaration, mounting, enable/disable | Stable |
| `core/models.py` | `PluginState` persistence | Stable |
| `core/admin.py` | Unfold admin for core models | Stable |
| `core/catalogue.py` | Plugin discovery & mounting | Stable |

### 1.2 Versioning Policy

```python
# core/__init__.py
__version__ = "2.0.0"  # Semantic versioning
# Major: Breaking plugin API changes
# Minor: New core features, backward compatible
# Patch: Bug fixes, internal improvements
```

---

## 2. Apps (Domain Layer)

Apps provide **domain-specific functionality** that plugins can reference but not modify. They are mounted at the project level.

### 2.1 App Inventory

| App | Label | Mount | Dependencies |
|-----|-------|-------|--------------|
| `apps.auth` | `auth` | `/api/auth/`, `/accounts/` | allauth |
| `apps.chat` | `chat` | `/chat/` | core, domain, learning |
| `apps.domain` | `shared` | (models only) | core |
| `apps.content` | `content` | Wagtail admin | core, wagtail |
| `apps.pages` | `pages` | `/` (landing), `/apis/*` | core, handlers |
| `apps.handlers` | `pages` | `/` (fusion) | core, fusion |
| `apps.events` | `events_api` | `/apis/events/` | core, domain |
| `apps.tasks` | `tasks` | `/tasks/` | core, domain |

### 2.2 App Development Rules

1. **Apps own their models** — No cross-app model dependencies
2. **Services over models** — Expose `services.py` for cross-app access
3. **Explicit imports** — `from apps.domain.models import Workspace`
4. **Admin in app** — `apps/<name>/admin.py` for Unfold registration
5. **Migrations isolated** — `apps/<name>/migrations/`

---

## 3. Plugins (Product Layer)

Plugins are **self-contained product modules** that can be enabled/disabled independently.

### 3.1 Plugin Declaration

```python
# core/catalogue.py
PLUGINS = {
    "learning": PluginEntry(
        name="learning",
        title=_("Learning"),
        icon="school",
        app_label="learning",
        app_config="plugins.learning.apps.LearningConfig",
        site_module="plugins.learning.site",
        application_attr="learning_application",
        url_prefix="learning",
        capabilities=frozenset({"learning", "translated-content"}),
        description=_("Course catalog, enrollment, progress and learner profile."),
    ),
    "ecomm": PluginEntry(...),
    "blog": PluginEntry(...),
    "portfolio": PluginEntry(...),
}

ROOT_MOUNTED = frozenset({"learning"})  # Skip /components/ mount
```

### 3.2 Plugin Structure

```
plugins/<name>/
├── __init__.py              # Exports models, version
├── apps.py                  # AppConfig with label
├── models/                  # Domain models
│   ├── __init__.py          # Exports all models
│   └── *.py
├── views/                   # View modules
│   ├── __init__.py          # Exports all views
│   └── *.py
├── forms/                   # Form classes
├── admin.py                 # Unfold ModelAdmin
├── wagtail_hooks.py         # Wagtail snippets
├── fusion.py                # Fusion Application
├── site.py                  # Mount point for fusion
├── urls.py                  # URL patterns (namespace=<name>)
├── api/                     # JSON APIs
├── management/commands/     # Seed, maintenance
├── migrations/              # Isolated migrations
├── templates/<name>/        # Django templates
├── static/<name>/           # Static assets (if any)
├── tests*.py                # Test modules
├── README.md                # Install/usage guide
└── tests/                   # Additional tests
```

### 3.3 Creating a New Plugin

```bash
# 1. Create plugin structure
mkdir -p plugins/myplugin/{models,views,forms,api,migrations,templates/myplugin,tests}

# 2. Add PluginEntry to core/catalogue.py
# 3. Add to INSTALLED_APPS in settings.py
# 4. Run migrations
python manage.py makemigrations myplugin
python manage.py migrate myplugin

# 5. Register in wagtail_hooks.py (if needed)
# 6. Add Unfold admin in admin.py
# 7. Write tests in tests_controls.py
```

### 3.4 Plugin Lifecycle

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Declared   │────▶│  Enabled    │────▶│  Mounted    │
│  (catalogue)│     │ (PluginState)│    │ (URLs/App)  │
└─────────────┘     └─────────────┘     └─────────────┘
       ▲                  │                  │
       │                  ▼                  ▼
       │            ┌─────────────┐   ┌─────────────┐
       └────────────│  Disabled   │   │  Unmounted  │
                    │ (PluginState)│   │ (URLs/App)  │
                    └─────────────┘   └─────────────┘
```

---

## 4. Publishing Workflow

### 4.1 Pre-Publish Checklist

```bash
# 1. Run full test suite
cd platforms/custom-platform/backend
python manage.py test core apps.chat plugins.learning -v 1

# 2. Verify migrations
python manage.py makemigrations --check --dry-run

# 3. Check fragment contract
python manage.py fragment_contract --check

# 3. Frontend checks
cd ../frontend
./node_modules/.bin/astro check
./node_modules/.bin/tsc --noEmit --skipLibCheck e2e/*.spec.ts

# 4. Lint spec
cd ../../..
python3 .agents/skills/spec-plan-docs/scripts/lint_plan.py \
  platforms/custom-platform/docs/plans/specs/custom-platform-controls --root .
```

### 4.2 Building Artifacts

```bash
# Frontend build (generates fusion.css, bundles)
cd platforms/custom-platform/frontend
./node_modules/.bin/tailwindcss -i src/styles/globals.css -o ../assets/static/css/fusion.css --minify

# Backend collectstatic
cd ../../backend
python manage.py collectstatic --noinput

# Docker build
cd ../..
docker compose -f docker-compose.yml -f docker-compose.override.yml build
```

### 4.3 Publishing to Registry

```bash
# Tag release
git tag -a v2.0.0 -m "Release v2.0.0: Plugin architecture + chat + quizzes"
git push origin v2.0.0

# CI/CD will:
# 1. Run tests in clean environment
# 2. Build Docker images
# 3. Push to registry (ghcr.io/...)
# 4. Deploy to staging
# 5. Run smoke tests
# 6. Promote to production (manual approval)
```

---

## 5. Extending with New Features

### 5.1 Adding a Feature to Existing Plugin

```bash
# Example: Add "certificates" to learning plugin
# 1. Add model in plugins/learning/models/certificate.py
# 2. Add admin in plugins/learning/admin.py
# 3. Add views in plugins/learning/views/certificates.py
# 3. Add URLs in plugins/learning/urls.py
# 2. Create migration
python manage.py makemigrations learning
# 3. Add tests in tests_controls.py
# 4. Update README.md
```

### 5.2 Cross-Plugin Communication

```python
# Use services, not direct model imports
# Good:
from plugins.learning.services.courses import CourseService
course = CourseService.get_by_slug(slug)

# Avoid:
from plugins.learning.models import Course  # Tight coupling
```

### 5.2 Plugin Capabilities

```python
# Declare capabilities in PluginEntry
capabilities=frozenset({
    "learning",           # Core learning features
    "translated-content", # i18n support
    "certificates",       # New capability
    "video-quizzes",      # Video-moment quizzes
    "chat-integration",   # Chat integration
})
```

---

## 6. Plugin Marketplace (Future)

### 6.1 Plugin Manifest

```json
{
  "name": "learning",
  "version": "2.1.0",
  "description": "Course catalog, enrollment, progress and learner profile",
  "author": "Operit Team",
  "license": "Proprietary",
  "capabilities": ["learning", "translated-content", "video-quizzes"],
  "dependencies": {
    "core": ">=2.0.0",
    "apps.chat": ">=1.0.0"
  },
  "entry_points": {
    "fusion_application": "plugins.learning.site:learning_application",
    "wagtail_snippets": [
      "plugins.learning.wagtail_hooks:CourseSnippetViewSet",
      "plugins.learning.wagtail_hooks:QuizSnippetViewSet"
    ],
    "unfold_admin": [
      "plugins.learning.admin:CourseAdmin",
      "plugins.learning.admin:QuizAdmin"
    ],
    "management_commands": [
      "seed_learning",
      "seed_e2e_user"
    ]
  }
}
```

---

## 7. Versioning & Compatibility

### 7.1 Compatibility Matrix

| Core Version | Learning | Chat | Ecomm | Blog | Portfolio |
|--------------|----------|------|-------|------|-----------|
| 2.0.x        | 2.1.x    | 1.0.x| 1.0.x | 1.0.x| 1.0.x     |
| 2.1.x        | 2.2.x    | 1.1.x| 1.1.x | 1.1.x| 1.1.x     |

### 7.2 Deprecation Policy

1. **Announce** deprecation in release notes (minor version)
2. **Maintain** deprecated API for 2 minor versions
3. **Remove** in next major version
4. **Document** migration path in upgrade guide

---

*Last Updated: 2026-12-19*  
*Maintainer: Custom Platform Team*