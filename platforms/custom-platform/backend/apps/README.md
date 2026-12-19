# Apps Tree

Django apps in `backend/apps/` are product/domain modules. They are **not** drop-in plugins; they may depend on shared models and settings.

## Namespace / mount map

| App | Python path | URL mount | URL namespace | Notes |
|---|---|---|---|---|
| `auth` | `apps.auth` | `/api/auth/` (allauth headless), `/accounts/` (allauth pages) | allauth | Auth flows; uses django-allauth |
| `chat` | `apps.chat` | `/chat/` | `chat` | Course/workspace messaging (PL-126..PL-127, PL-135) |
| `components` | `apps.components` | none (template tags/components) | — | Shared UI/template components |
| `content` | `apps.content` | Wagtail/admin via models/hooks | — | Wagtail content models (navigation, site settings) |
| `domain` | `apps.domain` | none (domain models/services) | — | Users/person/workspace/company/team domain |
| `events` | `apps.events` | `/apis/events/` | `events_api` | Event/calendar APIs |
| `handlers` | `apps.handlers` | root landing pages via `landing_pages_application` | `pages` | Fusion landing page handlers |
| `pages` | `apps.pages` | APIs/fragments + Wagtail page routes | `pages` (handlers) | Public pages, APIs, fragments, seeding |
| `tasks` | `apps.tasks` | `/tasks/` | — | Task center views |

## Separation rules

- Apps own domain behavior; cross-app access goes through explicit imports/services.
- `chat` depends on `apps.domain.models.Workspace` and `plugins.learning.models.Course` (FKs by string/model import in services/views).
- `domain` is the shared identity/workspace/company graph (`shared`/domain models).
- `pages`/`handlers` are the public web surface; they should not own plugin business logic.
- New app install: add to `INSTALLED_APPS`, run migrations, mount URLs only once, register admin in app `admin.py`.

## Conflict checks

- URL namespaces are unique (`chat`, `events_api`, `learning`, `pages`).
- Keep `/chat/` mounted before Wagtail catch-all.
- Do not re-register the same Django admin model in multiple modules.
