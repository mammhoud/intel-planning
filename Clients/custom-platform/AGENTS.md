# Custom Platforms Landing — AI Agent Instructions

**Path:** `Clients/custom-platform/`  
**Stack:** Astro 5 + Tailwind CSS 4 + HTMX + Alpine.js; Django 5.2 + Wagtail 7.4 + django-fusion

Read the repository root and `AGENTS.md` first. This file is the
project-level source of truth for the landing/catalog product.

## Boundary and layout

```text
Project: Clients/custom-platform/   (runtime identity supersedes structa-landing / structa-main)
├── frontend/                 # Astro 5 + Tailwind 4 + HTMX + Alpine.js
│   ├── src/                  # layouts, pages, components, lib, styles
│   ├── e2e/                  # Playwright site/backend/learning tests
│   └── package.json          # npm is absent on host — use bun (bun run check / bun run build)
├── backend/                  # Django 5.2 + Wagtail 7.4 + django-fusion
│   ├── apps/content/         # StreamField blocks + content templates
│   ├── apps/pages/           # Wagtail page models, APIs, migrations, tests
│   ├── apps/handlers/        # django-fusion PageHandlers, URL applications, middleware
│   ├── apps/handlers/fragments.py   # THE fragment contract (options / args / context)
│   ├── core/                 # shared plugin infrastructure (permissions, conditions,
│   │   │   │   registry, catalogue, site nav)
│   ├── core/site.py          # LandingModule — nav items, curated children, tree children
│   ├── plugins/              # product plugins: learning, blog, ecomm, portfolio (+ core)
│   ├── settings.py           # Self-contained settings (FUSION_RENDER_FIRST, FUSION_FRAGMENTS…)
│   ├── urls.py               # Admin, auth, /apis/*, /fragment/*, Wagtail routes
│   ├── templates/pages/partials/   # header, footer, breadcrumbs, cart_badge_anchor,
│   │   │   │                # page_content, about_subnav, skeleton, …
│   │   │   │                # fragments/page.html, fragments/brand.html
│   ├── apps/pages/templatetags/fusion_extras.py   # class_name filter + {% hx_nav %} tag
│   ├── apps/pages/management/commands/fragment_contract.py
│   │   │   │                                          # manage.py fragment_contract
│   ├── frontend/src/alpine.js    # Alpine entrypoint — plugins + island registry
│   ├── frontend/src/islands/    # islands: render-mode, product-grid, lang-filter, shop, magnetic
│   └── frontend/src/fusion/nav.ts   # HTMX navigation binding over fusion-js/modules/nav
├── assets/                   # Product SCSS, compiled CSS, images/media
├── docker-compose.yml        # Frontend/backend container composition (override: :18074/:13000)
├── docker-compose.override.yml  # host ports + CORS/CSRF origins
├── Makefile                  # Frontend + backend orchestration
├── AGENTS.md                 # Project-level agent instructions (this file)
├── README.md                 # Public-facing readme (quickstart + code map)
├── CONTEXT.md                # Project glossary / terminology
├── CHANGELOG.md              # Procurement history (for humans)
└── docs/                     # Product design, use cases, ADRs, fragment/island docs
    ├── fragments.md           # HTMX fragment contract: options / args / context
    ├── islands.md             # Island architecture (both roads)
    └── README.md              # Product documentation index
                                # Plans live in the central registry:
                                # docs/plans/custom-platforms/ (DOC-0095)
```

The frontend and backend are separate runtime surfaces but one product. Keep
API schemas, route names, render-mode behavior, translations, and navigation
contracts synchronized across both directories.

## Rendering contract

Custom Platforms Landing supports two roads:

1. **Django/Fusion road** — Wagtail page handlers render full HTML or HTMX fragments directly.
   A fragment is a swapped content region (`hx-get` → `/fragment/pages/<slug>/`, target `#page-region`,
   swap `innerHTML`, push the canonical page path into history). Both the full document and the fragment
   share the **same context builder** (`apps/handlers/fragments.build_page_context`), so they cannot drift.
2. **Astro/data API road** — Astro requests `/apis/*` JSON and renders full pages client-side.

Both roads mount the **same five islands** (`render-mode`, `product-grid`, `product-language-filter`,
`shop`, `magnetic`) and the **same fragment contract** (`GET /apis/fragments/`) that the frontend
renders its HTMX navigation attributes from.

**Fragment endpoint** — `/fragment/pages/<slug>/` — renders the shared Django content partial and is
safe to swap into an Astro shell. An `Accept: text/event-stream` request streams the same fragment as
one SSE `fragment` event (django-fusion streamer). An optional `?fragment=<name>` argument selects an
alternate view over the same page (`?fragment=about_services` → consolidated /about/services/).

**Fragment contract** — declared once in `apps/handlers/fragments.py` (`FRAGMENTS` tuple of
`FragmentSpec`): name, model, slug, args, route, template, fragment, context_extra, options.
Consumed by:

* the PageHandler views (`get_context_data` → `build_page_context`)
* the fragment endpoint (`/fragment/pages/<slug>/` → `build_page_context` + `HX-*` response headers)
* the frontend (`Header.astro`, `Footer.astro`, `Layout.astro` → HTMX attributes from `/apis/fragments/`)
* `manage.py fragment_contract` (print / validate; wired into `make check` and the `check` target)

📌 Fragment args are how endpoints resolve a page: detail pages take the Wagtail slug from the route;
index/singleton pages are pinned by their seeded slug. The Astro shell never hard-codes fragment URLs —
`Header.astro` and `Footer.astro` render HTMX attributes from `GET /apis/fragments/` (routes map), so a
new page is one backend declaration, never a frontend edit. Fragment options are the swap contract
(target / swap / push-url / scroll / timeout) — global defaults in `FUSION_FRAGMENTS`, per-fragment
overrides in the spec, resolved by `fragment_options()` and echoed as `HX-*` response headers.

**HTMX navigation** — `{% hx_nav href %}` (`fusion_extras.py`) renders the attributes for an internal
page link from the contract; external links get nothing. Used in `header.html` (nav + dropdowns),
`footer.html` (link columns), and the fallback link list. The Django road mirrors the client runtime
inline in `pages/base.html` (title / active nav / canonical URL / scroll / `fusion:navigated`).## Content and templates

- Wagtail page models and StreamField blocks live in `backend/apps/pages/` and `backend/apps/content/`.
- A block's template must preserve its StreamField `value` contract and remain safe for both full-page
  and fragment rendering.
- Use `{% comp %}` for django-fusion components; use `{% include_block %}` for Wagtail blocks and `{% include %}`
  only for dynamic/local includes.
- **HTMX navigation attributes** are rendered at build time from the backend contract (not hard-coded).
  Add a fragment to the `FRAGMENTS` tuple and the frontend attributes appear automatically; add an
  alternate view via `?fragment=<name>` and `context_overrides`.
- Product-specific templates and styles belong in this project. Do not move landing branding into
  `libs/django-fusion`.
- Keep CSS tokens shared between Astro and Django-generated output. Edit source styles and rebuild;
  do not hand-edit generated bundles.
- The **island registry** (`src/islands/index.ts`, `src/islands/registry.ts`) is the single place every
  page-level interactive component is listed. Add a new island there, mark its root with `data-island="<name>"`
  in Astro markup, and mirror the same `Alpine.data()` registration inline in `pages/base.html` for the
  Django road. See `docs/islands.md`.
## Commands

From `Clients/custom-platform/`:

```bash
cd Clients/custom-platform
make check              # config + Astro check + backend check (fragment_contract --check)
make build              # CSS + Astro production build
make contract           # print the HTMX fragment contract (options / args / context)
make contract-check     # validate the contract — exit non-zero on drift
make backend-migrate
make backend-seed
make backend-dev        # Django on 8074
make backend-check      # Django system checks + fragment_contract --check
make backend-test       # apps.pages tests
make css                # compile Tailwind globals → assets/static/css/fusion.css
```

From `Clients/custom-platform/backend/`:

```bash
cd backend
make check              # Django system checks + fragment_contract --check
make test               # apps.pages tests
make contract           # print the fragment contract
make contract-check     # validate (CI gate)
make migrate
make seed
make dev                # Django dev server (8074)
```

From the repository root with the dispatcher:

```bash
cd projects
make check WEBSITE=custom-platform
make test WEBSITE=custom-platform
make contract WEBSITE=custom-platform       # prints the fragment contract
```

**Tooling note:** the host has **no `node` / `npm`** — use **`bun`** (`bun run check`,
`bun run build`, `bun test`). The `make build` / `make dev` targets delegate to bun via the
frontend `package.json` scripts.

The backend Makefile uses the workspace `uv` environment. A fresh local backend usually needs
`make backend-migrate` and `make backend-seed` before page rendering is useful.
Do not run seed/reset commands against a shared or production database.


## Testing checklist

- Backend model/page/API change: targeted `backend` tests plus `make backend-check` (which includes
  `fragment_contract --check`).
- Astro page/client change: `bun run check` + `bun test` (no `npm` on host), and E2E when the route or
  browser behavior changes.
- **Shared fragment contract change:** test both the Django/Fusion and Astro roads. Add/update
  `apps/pages/tests.py::FragmentContractTestCase` (contract API, `HX-*` headers, `?fragment=`
  alternate view, template tag) and a frontend test in `frontend/tests/` for the affected helper.
- **New island:** add its `IslandDefinition` to `src/islands/ISLANDS`, add the `data-island` marker, and
  add a focused test (`frontend/tests/islands.test.mjs` observes the manifest; a behavior test lives
  next to the island module).
- Asset change: run `make css` / `bun run build` and verify that generated files are intentionally updated.
- **Contract drift**: `manage.py fragment_contract --check` must pass (templets, names, args, routes).

## Fragment contract (the one declaration)

[`apps/handlers/fragments.py`](backend/apps/handlers/fragments.py) is the single declaration of every
HTMX page fragment — its `FragmentSpec` records name, model, slug, **args** (URL kwargs consumed by
the endpoint), **options** (swap target/strategy/push-url/scroll/timeout), and **context**
(guaranteed context keys + per-page extras).

It is read by:

* the PageHandler views (`LandingPageView.get_context_data` → `build_page_context(request, page)`)
* the fragment endpoint (`apps/pages/api.page_fragment_api` → same context + `HX-*` response headers)
* the frontend (`Header.astro`, `Footer.astro`, `Layout.astro` → HTMX attributes from
  `GET /apis/fragments/`)
* `manage.py fragment_contract` / the `check` target / the `contract` and `contract-check` Makefile
  targets

This is the **one source of truth** for fragment options, args, and context on this site — not a
scattered set of per-view helpers. The contract payload is validated by
`manage.py fragment_contract --check` (missing templates, duplicate names, detail fragments without
args, pages without a public route) and printed by `make contract` (machine payload) and
`manage.py fragment_contract` (human summary).

**Globalized django-fusion integration:** `core/registry.py` publishes every product plugin's
capabilities to the fusion plugin registry (`django_fusion.plugins.plugins`) via `register_plugin_specs`;
the fragment endpoint's `fragment_options()` wraps `django_fusion.plugins.plugins.detect(request)` so a
fragment response can report which plugin features the request used without every view teaching itself the
header contract. `FUSION_FRAGMENTS` in `settings.py` is the single place deployment-level swap options
live (target / swap / push_url / scroll / timeout), mirrored by the frontend (`src/fusion/nav.ts`
defaults / the fusion-js `modules/nav.ts` contract). The ASTRO frontend binding is
`src/fusion/nav.ts` (thin wrapper over `fusion-js/modules/nav`); the Django road mirrors the same runtime
inline in `pages/base.html`.

## Content and templates

- Wagtail page models and StreamField blocks live in `backend/apps/pages/` and `backend/apps/content/`.
- A block's template must preserve its StreamField `value` contract and remain safe for both full-page
  and fragment rendering.
- Use `{% comp %}` for django-fusion components; use `{% include_block %}` for Wagtail blocks and `{% include %}`
  only for dynamic/local includes.
- **HTMX navigation attributes** are rendered at build time from the backend contract (not hard-coded).
  Add a fragment to the `FRAGMENTS` tuple and the frontend attributes appear automatically; add an
  alternate view via `?fragment=<name>` and `context_overrides`.
- Product-specific templates and styles belong in this project. Do not move landing branding into
  `libs/django-fusion`.
- Keep CSS tokens shared between Astro and Django-generated output. Edit source styles and rebuild;
  do not hand-edit generated bundles.
- The **island registry** (`src/islands/index.ts`, `src/islands/registry.ts`) is the single place every
  page-level interactive component is listed. Add a new island there, mark its root with
  `data-island="<name>"` in Astro markup, and mirror the same `Alpine.data()` registration inline in
  `pages/base.html` for the Django road. See `docs/islands.md`.
- Template tag: `{% hx_nav href %}` (`apps/pages/templatetags/fusion_extras.py`) renders HTMX attributes
  for an internal page link from the same contract the frontend uses. Used in `header.html` and
  `footer.html`.
