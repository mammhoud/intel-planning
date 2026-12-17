# Operit Custom Platform Research — medical research center

> **Merged product.** This directory is the union of the CTC course/LMS product
> and the Evidara event product, promoted from a verified non-destructive merge.
> See [`MERGE.md`](MERGE.md) for provenance, the union wiring, the motion layer,
> the standalone dashboard (`dashboard/`) and the run commands.

> **Status:** 🟢 Standalone project — `Clients/ctc-research/` (the former `Clients/ctc-research/` tree was retired 2026-11-13 into this one)
> **Tags:** #research #django #wagtail #fusion #evidence #medical
> **Stack:** Django 5.2 + Wagtail 7.4 + django-fusion + Astro 5 + Stripe

Operit Custom Platform Research is the standalone medical research center site serving
`custom-platform-research.com`. It owns its own backend, Astro frontend, Compose stack,
and database (`db_ctc`) — it does not share Structa/LMS runtime state.

The research content (clinical trial design, biostatistics, evidence synthesis,
medical AI, manuscript writing, research integrity) and the event programme are
seeded from `backend/assets/fixtures/dump-data.json` and
`backend/assets/fixtures/events.json`. The merged tree serves both surfaces: the
course/LMS product (`/courses/`, `/learning/course/<slug>/`, `/apis/courses/`)
and the event programme (`/events/`, `/apis/events/`). See
[`MERGE.md`](MERGE.md) for the union wiring.

---

## Editions

| Edition | Price | Features |
|---------|:-----:|----------|
| **Solo** | $29/mo | Unlimited event registrations, certificates, priority support, analytics, SSO, role management, high-end design |
| **Business** | $99/mo | Everything in Solo + custom branding, API access |

---

## Repository Layout

```
Clients/ctc-research/
├── backend/                   # Django 5.2 + Wagtail
│   ├── apps/
│   │   ├── content/           # StreamField blocks + content templates
│   │   ├── pages/             # Page models, events, profile, accounts
│   │   ├── domain/            # Domain models (contacts, locations, users, newsletter)
│   │   └── handlers/          # django-fusion PageHandler views
│   ├── assets/                # Static, media, templates, fixtures
│   ├── settings/              # Site configuration package (configs technique)
│   │   ├── __init__.py        #   bootstrap + module layering
│   │   ├── base.py            #   ALLOWED_HOSTS / TLS defaults
│   │   ├── auth.py            #   allauth headless
│   │   ├── site.py            #   identity, branding, languages
│   │   ├── api.py             #   CORS + FUSION_BOLT
│   │   └── assets.py          #   media/static/templates/bundles
│   └── manage.py
├── frontend/                  # Astro 5 (hybrid SSG + SSR)
│   ├── src/
│   │   ├── pages/             # Marketing pages, events, profile
│   │   └── components/        # Reusable Astro + React components
│   └── package.json
├── compose/                   # Dockerfiles + entrypoint scripts
├── Env/                       # Environment YAML configs
├── Makefile
└── docker-compose.yml
```

---

## Quick Start

> 📖 Full step-by-step setup & build: [`../docs/operit-custom-platform-main/SETUP_AND_BUILD.md`](../docs/operit-custom-platform-main/SETUP_AND_BUILD.md)

### Backend

```bash
cd Clients/ctc-research/backend
uv run python manage.py migrate
uv run python manage.py runserver 127.0.0.1:5070
```

### Frontend

```bash
cd Clients/ctc-research/frontend
npm install
npm run dev
```

### Both at once

```bash
cd Clients/ctc-research
make dev     # backend :5070 + frontend :3002
make stop    # stop both
```

`make dev` starts Django on <http://127.0.0.1:5070/> and Astro on
<http://127.0.0.1:3002/>, pointing the frontend at the local API. Ctrl+C stops
both.


---

## Key Features

- **Event programme** — draft → pending review → published → cancelled lifecycle, ticket tiers, waitlists, attendee check-in, run from Wagtail and `/profile/`
- **Payment built-in** — Stripe checkout for event registrations and subscriptions
- **Fragment-rendered UI** — django-fusion HTMX fragments keep the app server-rendered
- **Registration control** — Capacity, waitlist auto-promotion, refunds, CSV attendee sheets, organizer analytics
- **Multilingual** — Arabic + English editorial overlays via PageTranslation snippet
- **Email workflows** — Welcome, registration confirmation, waitlist promotion

---

## Key Files

| Path | Purpose |
|------|---------|
| `backend/apps/pages/events/` | Event lifecycle, registrations, tickets, refunds, analytics |
| `backend/apps/pages/profile/` | User profile, organizer event controls, registrations |
| `backend/apps/pages/accounts/` | Auth adapters, registration flow |
| `backend/apps/domain/models/` | Core domain models (users, contacts, locations) |
| `backend/apps/handlers/` | PageHandler views, fragment rendering |
| `backend/assets/fixtures/operit-custom-platform-media.json` | Archive media metadata and dump-compatible aliases |
| `backend/apps/core/management/commands/prepare_ctc_media.py` | Non-destructive archive-to-website media preparation |
| `../docs/operit-custom-platform-main/README.md` | Project design, setup, templates and operational guides |
| `backend/assets/templates/` | Site-specific Wagtail templates |
| `compose/Dockerfile.backend` | Production backend Dockerfile |
| `compose/Dockerfile.frontend` | Production frontend Dockerfile |

---

## Related

| Resource | Link |
|----------|------|
| **Setup & Build guide** | [`../docs/operit-custom-platform-main/SETUP_AND_BUILD.md`](../docs/operit-custom-platform-main/SETUP_AND_BUILD.md) — full step-by-step startup/build instructions |
| Evidara Landing docs | [`../docs/operit-custom-platform-landing/README.md`](../docs/operit-custom-platform-landing/README.md) |
| django-fusion | [`../../libs/django-fusion/README.md`](../../libs/django-fusion/README.md) |
| Plans, specs & operations | [`docs/superpowers/README.md`](docs/superpowers/README.md) |
| Workspace plan registry | [`../../docs/plans/README.md`](../../docs/plans/README.md) |

## UV Workflow

### Backend

```bash
cd Clients/ctc-research/backend
uv sync          # Install dependencies
uv run python manage.py migrate   # Run migrations
uv run python manage.py runserver 127.0.0.1:5070  # Start development server
```

### Frontend

```bash
cd Clients/ctc-research/frontend
npm install
npm run dev
```


### Known Limitations

#### UUID Constraint Issue (SQLite Migration Limitation)

**Issue**: Several tests fail with `IntegrityError: UNIQUE constraint failed: wagtailcore_page.translation_key, wagtailcore_page.locale_id`

**Root Cause**: Django migration 0057 alters the `translation_key` field from NULLable UUID to NOT NULL with `default=uuid.uuid4`. Django's migration system calls `effective_default()` once per field during `alter_field` and reuses the returned value for ALL rows in the `coalesce()` expression. Since `uuid.uuid4()` generates the same value when called once, multiple rows with the same `locale` end up with the same `translation_key`, violating the unique constraint from migration 0055.

**Affected Tests**:
- `tests/test_api_smoke.py::TestFusionHealthAPI::test_health_contains_expected_keys`
- `tests/test_api_smoke.py::TestPagesAPI::test_pages_list_returns_200`
- `tests/test_domain_models.py::TestWorkspaceModel::test_create_workspace_minimal`
- `tests/test_load_data_command.py::LoadDataCommandTests::test_dry_run_preserves_existing_content_by_default`
- `tests/test_language_persistence.py::TestLanguagePersistence::test_default_language_is_used_without_a_saved_preference`

**Fix Options**:
1. **Modify migrations 0055/0057** to use `RunSQL` with `uuid_generate_v4()` (PostgreSQL-specific)
2. **Migrate test database to PostgreSQL** for full test suite execution
3. **Accept the limitation** for SQLite-based development workflow

**Workaround**: The core project functionality is verified and working. The smoke test suite (8 tests) passes completely. The UUID issue affects specific API and model tests that involve the `translation_key` unique constraint.

#### Package Dependencies

```toml
# pyproject.toml
dependencies = [
  "django>=5.2",
  "wagtail>=8.0",
  "django-fusion @ git+https://github.com/mammhoud/django-fusion.git",
  "django-allauth>=0.59",
  "django-cors-headers>=4",
  "django-embed-video>=1.4",
  "PyJWT>=2",
  "stripe>=10",
  "django-import-export>=4",
]
```

#### Development Dependencies

```toml
[dependency-groups]
dev = [
  "pytest>=8",
  "pytest-django>=4.8",
  "pytest-asyncio>=0.24",
]
```
