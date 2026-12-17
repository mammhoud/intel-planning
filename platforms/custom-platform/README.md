# Custom Platforms — unified product (`Clients/custom-platform`)

> **Rename note:** this project moved from a nested layout to
> `Clients/custom-platform/`. The runtime identity (container names
> `structa-main-*`, images, `DJANGO_SITE=structa-main`) is intentionally preserved
> so volumes and deployed environments stay valid; `WEBSITE=structa-main` remains
> a legacy alias for `WEBSITE=custom-platform`.

> **Status:** 🟢 Active — unified Custom Platforms product (marketing shell + LMS)
> **Tags:** #structa #landing #lms #astro #django #wagtail #aha-stack #fusion #fragment-contract #islands
> **Stack:** Astro 5 + Tailwind CSS 4 + HTMX + Alpine.js (frontend) · Django 5.2 + Wagtail 7.4 + django-fusion (backend)

Custom Platforms is the unified Custom Platforms product, merging the Custom Platforms Landing
marketing shell with the Custom Platforms LMS learning platform (courses, enrollment,
progress, profiles, assistant). It serves both the public/catalog pages and
the learning application from one Astro frontend and one Django + Wagtail
backend, using the **AHA stack** (Astro + HTMX + Alpine.js) with django-fusion
`PageHandler` views for server-rendered HTML and HTMX fragments.

> This directory was previously documented as a plain Custom Platforms Landing slice;
> that (older) landing-only variant was merged into this unified product.

## Why this project exists

Custom Platforms is the canonical product boundary: one frontend and one backend that
cover marketing/catalog pages, learning journeys, and AI-assistant surfaces.
Every editable section is a Wagtail StreamField; every dynamic interaction is
an HTMX fragment or an Alpine island — no large client-side bundle.

| Factor | Approach in Custom Platforms |
|--------|:------------------:|
| Client JS shipped | Minimal (~30KB HTMX + Alpine) |
| Rendering | django-fusion `PageHandler` (full HTML + HTMX fragments) |
| Fragment contract | One declaration (`apps/handlers/fragments.py`): options / args / context; validated by `fragment_contract --check`, consumed by `GET /apis/fragments/` and the frontend shell |
| HTMX navigation | `{% hx_nav href %}` tag + frontend binding from `/apis/fragments/` routes |
| Islands | Five page-level interactive components registered in one registry (`src/islands/`); both roads mount the same components; shop keeps cart state via `fusion:cart-changed` / `fusion:navigated` |
| Dynamic interactions | HTMX fragments + Alpine.js islands |
| Content editing | Wagtail CMS StreamFields |
| Learning | Courses, enrollment, progress, profile, certificates |

## Repository layout

```
Clients/custom-platform/
├── frontend/                 # Astro 5 + Tailwind 4 + HTMX + Alpine.js
│   ├── src/
│   │   ├── layouts/          # Document shell, SEO, theme, AHA runtime (main id=page-region)
│   │   ├── pages/            # Landing, courses, blog, brand, assistant, profile, …
│   │   ├── components/       # ui/, blocks/, layout/, AssistantPanel
│   │   ├── lib/              # api.ts (cachedFragmentContract / cachedFragmentRoutes), site config, translations
│   │   ├── islands/          # islands: render-mode, product-grid, lang-filter, shop, magnetic
│   │   ├── fusion/nav.ts     # HTMX navigation binding over fusion-js/modules/nav
│   │   └── styles/globals.css# Tailwind 4 + Fusion tokens + .dark variant
│   └── package.json
├── backend/                  # Django 5.2 + Wagtail 7.4 + django-fusion
│   ├── apps/
│   │   ├── content/          # StreamField blocks + content templates
│   │   ├── pages/            # Page models + seed_pages + tests + **fragment_contract** command
│   │   ├── learning/         # Courses, enrollments, progress, profile
│   │   ├── domain/           # Domain models (users, contacts, locations, …)
│   │   ├── handlers/         # django-fusion PageHandler views + **fragments.py**
│   │   │   │                #        (THE fragment contract: options / args / context)
│   │   ├── auth/             # Allauth adapters
│   │   ├── components/       # Shared django-fusion components
│   │   ├── core/             # Core app scaffolding (permissions, conditions, registry,
│   │   │   │   │   catalogue, site nav)
│   │   └── tasks/            # Background tasks
│   ├── plugins/              # product plugins: learning, blog, ecomm, portfolio (+ core)
│   ├── templates/pages/partials/   # header, footer, breadcrumbs, cart_badge_anchor,
│   │   │   │                # page_content, about_subnav, skeleton, …
│   │   │   │                # fragments/page.html, fragments/brand.html
│   │   │   │                # templatetags/fusion_extras.py  →  {% hx_nav %} tag
│   ├── assets/               # Django-served static (bundles, skeleton manifest)
│   ├── settings.py / urls.py / Makefile
├── assets/                   # Product SCSS, compiled CSS, images/media
├── docker-compose.yml
├── docker-compose.override.yml   # host ports (18074/13000) + CORS/CSRF origins
├── Makefile                  # Frontend + backend orchestration + **contract** / **contract-check**
├── AGENTS.md                 # Project-level agent instructions
├── README.md                 # This file
├── CONTEXT.md                # Project glossary / terminology
├── CHANGELOG.md              # Procurement history (for humans)
└── docs/                     # Product design, use cases, ADRs, fragment/island docs
    ├── fragments.md           # HTMX fragment contract: options / args / context
    ├── islands.md             # Island architecture (both roads)
    ├── README.md              # Product documentation index
    └── plans/                 # Master plan + contemporary AHA / render plans
```

## Quick start

> 📖 Full step-by-step setup, build, deployment, and render-flow reference: [`docs/documentation/README.md`](docs/documentation/README.md) and [`docs/landing-fusion-render-flow.html`](docs/landing-fusion-render-flow.html)

### Commands

| Target (project root) | Purpose |
|-----------------------|---------|
| `make dev` | Astro dev server |
| `make build` | CSS + Astro production build |
| `make build-prod` | Explicit production build (CI) |
| `make css` | Compile Tailwind globals → `assets/static/css/fusion.css` |
| `make check` | Astro diagnostics + backend check (incl. `fragment_contract --check`) |
| `make contract` | Print the HTMX fragment contract (options / args / context) |
| `make contract-check` | Validate the contract — exit non-zero on drift (CI gate) |
| `make e2e` | Browser smoke test (requires both servers) |
| `make install-assets` / `build-assets` | Webpack assets for Django |
| `make skeleton-manifest` | Regenerate skeleton manifest |
| `make backend-*` | Delegate to `backend/Makefile` (migrate, seed, dev, check, test, contract, help) |
| `make clean` | Remove build artifacts |

### Frontend (Astro)

```bash
cd Clients/custom-platform
just install          # workspace venv (uv sync) + bun install
make dev              # http://localhost:3000
make check            # astro check (ts check)
bun test              # frontend unit tests (no npm on host)
```

### Backend (Django + Wagtail)

```bash
cd Clients/custom-platform/backend
just install          # workspace venv (uv sync)
make migrate          # makemigrations + migrate (SQLite)
make seed             # create site + full page tree (idempotent)
make dev              # http://localhost:8074 — Wagtail admin at /admin/
make check            # django system checks
make test             # apps.pages tests
```

### Full setup in one go (project root)

```bash
cd Clients/custom-platform
make backend-migrate
make backend-seed
make backend-dev      # Django :8074
# second terminal
make dev              # Astro :3000
```

> Full detailed steps — prerequisites, asset builds, tests, production
> build, Docker, troubleshooting — are in
> [`docs/documentation/README.md`](docs/documentation/README.md).

## Deployment

```bash
# Local Compose overlay — publishes :8074 and :3000
make validate-local
make deploy-local

# Production base Compose — no local override
make validate-production
make deploy-production
```

The project Makefile is the single command surface; run the targets directly
from `Clients/custom-platform/`.

The repository dispatcher remains available from the repository root with
`WEBSITE=structa-main`; `structa-lms`, `structa-landing`, `lms`, and `structa` are
compatibility aliases where supported.

### Features

- **Marketing/catalog shell** — landing, company, services, products,
  contact, FAQ, privacy, brand, blog, AI-agents pages
  + HTMX navigation (fragment contract + `hx_nav` tag)
- **Learning platform** — course catalog + detail, enrollment, progress,
  profile, certificates
- **AI assistant** — `AssistantPanel` surfaces wired through HTMX
- **Wagtail-driven content** — every section editable via StreamFields
- **django-fusion views** — `PageHandler` renders full HTML or HTMX
  fragments; skeleton loading on both roads
- **Fragment contract** — one declaration (`apps/handlers/fragments.py`): options / args / context;
  validated by `fragment_contract --check`, consumed by `GET /apis/fragments/` and the frontend shell.
- **HTMX navigation** — `{% hx_nav href %}` template tag + frontend binding from `/apis/fragments/` routes;
  adds hx-* attributes to internal links at build time.
- **Islands** — five page-level interactive components registered in one registry (`src/islands/`); both roads
  mount the same components; shop keeps cart state via `fusion:cart-changed` / `fusion:navigated`.
- **Dark mode** — persisted theme toggle, FOUC-free init, cross-tab sync
- **Multilingual** — Arabic + English editorial overlays

## Commands reference

| Target (project root) | Purpose |
|-----------------------|---------|
| `make dev` | Astro dev server |
| `make build` | CSS + Astro production build |
| `make build-prod` | Explicit production build (CI) |
| `make css` | Compile Tailwind globals → `assets/static/css/fusion.css` |
| `make check` | Astro diagnostics + backend check (incl. `fragment_contract --check`) |
| `make contract` | Print the HTMX fragment contract (options / args / context) |
| `make contract-check` | Validate the contract — exit non-zero on drift (CI gate) |
| `make e2e` | Browser smoke test (requires both servers) |
| `make install-assets` / `build-assets` | Webpack assets for Django |
| `make skeleton-manifest` | Regenerate skeleton manifest |
| `make backend-*` | Delegate to `backend/Makefile` (migrate, seed, dev, check, test, contract, help) |
| `make clean` | Remove build artifacts |

## Fragment contract

The fragment contract (`apps/handlers/fragments.py`) is the single declaration of every
HTMX page fragment on this site — one `FragmentSpec` per page records its name, model,
slug, **args** (URL kwargs the endpoint consumes), **options** (swap target/strategy/
push-url/scroll/timeout), and **context** (guaranteed context keys + per-page extras).

It is consumed by the PageHandler views, the fragment endpoint (`/fragment/pages/<slug>/`),
the frontend shell (`Header.astro`, `Footer.astro`, `Layout.astro` → HTMX attributes from
`GET /apis/fragments/`), and `manage.py fragment_contract` (print / validate; wired into
`make check` and the `check` target).

- `make contract` / `make contract-check` — print / validate the contract.
- `manage.py fragment_contract` / `--json` / `--check` — the command surface.
- HTMX attributes are rendered at build time from the contract — a new page is one backend
  declaration, never a frontend edit (add it to `FRAGMENTS`, mark alternate views with
  `?fragment=<name>` + `context_overrides`).

Documentation: [`docs/fragments.md`](docs/fragments.md).

## Islands

Five page-level interactive components are registered in one registry (`src/islands/`):
`render-mode`, `product-grid`, `product-language-filter`, `shop`, `magnetic`. Both roads
mount the same components; the shop island keeps cart state via
`fusion:cart-changed` / `fusion:navigated`.

Documentation: [`docs/islands.md`](docs/islands.md).

## Verification state

Both roads are verified as one publishable product:

- **Backend** — 288 Django tests pass (`python manage.py test`); `make backend-check` runs
  system checks plus `fragment_contract --check` (19 fragments) and the header-page sweep.
- **Frontend** — `bun run check` (0 errors / 24 hints, 141 files), `bun run test`
  (41 unit tests), `make build` (70 pages).
- **End-to-end** — the Playwright suite covers both roads: 63 specs — RTL at 1440/390px,
  language switching, the profile tab surface, the cart/checkout journey and the
  profile-cart-orders account flows.

Open work is tracked in [`docs/plans/README.md`](../../docs/plans/README.md) §13 — one
architecture item (C7, Astro request-scoped content language) plus the final
Docker/Traefik production rollout gates.

## See also

- [`docs/documentation/README.md`](docs/documentation/README.md) — project-local documentation index
- [`docs/fragments.md`](docs/fragments.md) — HTMX fragment contract (options / args / context)
- [`docs/islands.md`](docs/islands.md) — island architecture (both roads)
- [`docs/plans/custom-platforms/mahmoud/flows-and-routes.md`](../../docs/plans/custom-platforms/mahmoud/flows-and-routes.md) — Mermaid diagrams: the two render roads, HTMX navigation, every navigatable route, the profile tab surface, the islands registry
- [`docs/landing-fusion-render-flow.html`](docs/landing-fusion-render-flow.html) — project-local render-flow reference
- [`docs/documentation/README.md`](docs/documentation/README.md) — canonical product documentation
- [`docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md`](../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md) — accepted command/render plan
- [`docs/plans/README.md`](../../docs/plans/README.md) — product plan registry (plugins, navigation, moderation, asset fixes)
- [`../../libs/django-fusion/README.md`](../../libs/django-fusion/README.md) — component library
