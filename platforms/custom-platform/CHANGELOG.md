# Custom Platforms Landing changelog

All notable Custom Platforms Landing changes are recorded here.

## 2026-12-05 - Register closure (C1–C9), one-renderer pages, both-road parity

The 2026-11-23 pass recorded what was open. This pass changed the tree and closed
eight of the nine register items; only C7 (Astro request-scoped content
language) remains, and it is an architecture decision rather than a gap.

### Added

- **Public member card** — `backend/apps/domain/services/profiles/cards.py` is
  the one payload builder and `backend/apps/pages/templates/pages/partials/profile_card.html`
  the one partial. `/people/<username>/` (`PublicProfileCardView`) serves a full
  document or an HTMX card-only fragment with the tier's headers: `Cache-Control`,
  `Vary: Cookie, HX-Request`, and `X-Robots-Tag: noindex` on collapsed cards.
  Private tabs send `Cache-Control: private, no-store, max-age=0`.
- **Subscription controls** — `EnrollmentControlView` at
  `profile/settings/learning/enrollment/<pk>/<status>/` pauses/resumes an
  enrollment and answers as a fragment swapped into `#profile-panel`. Unknown
  statuses and other accounts' enrollments 404; anonymous visitors go to login.
  The learning tab now lists *every verified enrollment* so a paused
  subscription keeps its resume control.
- **Profile data tabs through django-fusion** — `ProfileTabView` builds
  `rows` + `table_headers`; `profile_panel.html` renders them with
  `{% comp "fusion/components/table.html" %}` (the canonical library name — the
  project-local `components/table.html` does not resolve).
- **Instructor Person row** seeded in `seed_learning` (`mammhoud`, "Mahmoud
  Ezzat"); both course-detail serializers take an explicit `viewer`
  (`_course_detail_dict(course, viewer=None, language=…)` and
  `course_detail_to_dict(course, viewer=None)` — the latter fixed a latent
  `NameError`).
- **Arabic page-copy overlay** — `content_pagetranslation` now carries a `home`
  Arabic row (title "الرئيسية" + a translated search description) plus the
  English identity fallback; `_apply_page_translation` applies the overlay to
  page payloads and the fragment context exposes it as `localized_content`.
- **Six legacy-route shims on the Astro road** — `/company/`, `/software-engineering/`,
  `/ai-agents/`, `/cloud-engineering/`, `/cost-optimization/` and `/monitoring/`
  now 301 to their replacements, matching the Django table. 13/13 legacy URLs
  answer identically on both roads (previously 7 404'd on the Astro road).
- **`docs/plans/flows-and-routes.md`** — Mermaid diagrams for the two render
  roads, HTMX navigation, every navigatable route and its renderer, the profile
  tab surface and the islands registry.

### Changed

- **`award-nights`, `conferences` and `brand`** now render through one
  `<BackendPage slug>` shell instead of duplicating markup in Astro and Wagtail.
- **Phase and prompt pages render as real documents on both roads** —
  `services/phases/[slug].astro` and `.../prompts/[prompt_slug].astro` were
  301-chains to `/about/services/` → `/services/`; they now render the same
  Wagtail page the Django road serves.
- **`brand.html` title is data-driven** — it hard-coded `Brand kit` while the
  Astro road showed the Wagtail `Brand`; all page titles now read
  `{{ localized_content.title|default:page.title }}`. 17/17 title parity.
- **Alpine magics follow the context, not a global rule.** Inline
  `x-data`/`x-init` expressions use bare `$el` / `$refs` / `$watch` / `$data`
  (fixed in `LoginModal`, `SearchBar`, `ContactForm`, `ShareButtons`); factories
  in `src/islands/` keep `this.$el` / `this.$nextTick`. Getting it backwards
  threw at runtime and killed the page's globals.
- **`src/fusion/fragments.ts` resolves the fragment-attribute ambiguity by
  shape** — django-fusion stamps the fragment *name*, fusion-js documents the
  same attribute as a *URL*. `isFragmentEndpoint()` now hydrates only
  URL-shaped values, which removed 12 stray 404s on the Astro road
  (`/shop/shop`, `/brand/brand`, `/about/about`, `/award-nights/features`, …).
- **`LanguageSwitcher.astro`** no longer references a module-scope function
  from an inline script — it was throwing, so `window.__FUSION_API_BASE` stayed
  `undefined` and the four globals it feeds were dead. Now an inline twin
  driven by a `langDirs` map from `LANG_META`.
- **`seed_e2e_user._reset_cart`** deletes the account's `Cart` (cascading to
  `CartItem`) so an interrupted run cannot skew later counts; covered by
  `test_refreshes_the_account_cart_so_runs_are_hermetic`.
- **Roles: Django groups are the single role concept.** `UserRole` is no longer
  part of `apps.pages.models`; `ca_user_role` stays 0; `Moderators`, `Editors`
  and `Moderator Group` carry the permissions.

### Documentation

- `docs/plans/README.md`: §13 now carries one open item (C7); §13.2 records the
  2026-12-05 closure with evidence; header/status lines refreshed.
- `docs/plans/webinars-accounts-language.md`: status updated, §8.2 closed rows
  and a new §9 register pass with per-row proof.
- `docs/fragments.md`: new section "One attribute, two conventions".
- `docs/documentation/README.md` index, `README.md` verification state and `CONTEXT.md`
  membership glossary updated.

### Verification

Backend `python manage.py test` **288 OK** (180 in `apps.pages`),
`plugins.learning` 41 OK; `bun run check` 0 errors / 24 hints (141 files);
frontend unit suite **41/41**; `make build` **70 pages**; `make contract-check`
19 fragments; Playwright **63 passed / 0 failed** on both roads;
`rtl-overflow.mjs` 0 overflow and `lang-check.mjs` correct `lang`/`dir` at
1440 and 390.

## 2026-11-23 - Catalogue volume, parity gate in CI, design resource plan

### Added

- **Two more published webinars**, closing W1's catalogue target (`>= 3`):
  `EXTRA_COURSES` in
  `backend/plugins/learning/management/commands/seed_learning.py` seeds
  `wagtail-content-operations` and `progressive-enhancement-forms` (2 modules
  and 6 lessons each, free, certificate enabled). The seed only creates missing
  rows, so Wagtail edits survive later runs.
- **`text-parity` CI job** in `.github/workflows/structa-render-road.yml`: one
  SQLite migrate + seed, Django on `:8074`, Astro dev on `:3000`, a bounded
  wait-for-both, then `scripts/parity_check.py --json`; server logs are uploaded
  when it fails. `make parity` is no longer a manual-only gate.
- **`docs/plans/design-system-and-shared-resources.md`** — where every shared
  design resource lives (tokens, Astro primitives, Django partials, admin theme,
  motion contracts, `Clients/configs/` and `Clients/assets/`), the two-road
  change rule, and the open design list D1–D4.

### Changed

- `docs/plans/README.md`: design plan added to the directory table;
  §12 records the design pass and §13 is the product-wide open register
  (C1–C9) with the items closed by this pass.
- `docs/plans/webinars-accounts-language.md`: W1 seed volume marked delivered
  and a §8 completion pass records what changed and what did not.
- `Clients/platform/CHANGELOG.md` + README now point at this tree as canonical
  for plans and docs.
- `backend/Makefile` `seed` target now runs `seed_learning` as well, so a fresh
  environment and `make seed` reproduce the three-webinar catalogue.

### Verification

- `manage.py seed_learning` run twice: first run created the two webinars,
  second run created nothing (`Found webinar …`). `learning_course` = 3
  published, `learning_module` = 8, `learning_lesson` = 24.
- `/apis/courses/` returns 3 courses; `/webinars/` renders the new titles.
- The backend and frontend suites were **not** re-run for this pass, and the new
  CI job has not run in GitHub Actions yet.

## 2026-11-22 - Header chrome, navigation ownership, newsletter states, parity tooling

Covers `d5dc4577` … `0911c9f2` on `generic` (2026-11-18 → 2026-11-22), the
commits that landed after the catalogue entry below.

### Changed

- **Navigation is API-owned.** The "hide Home on the home page" rule moved out of
the templates into the navigation API (`backend/apps/pages/api.py`,
`backend/core/site.py`), so both roads apply one rule instead of each template
deciding: `45d88273` introduced the flag, `fe444f47` made the API the owner and
deleted the per-page template conditionals.
- **Header rebuilt around a brand-mark lockup** (`components/ui/BrandMark.astro`,
`layout/Header.astro`, `pages/partials/header.html`), with the cart surface and
the language switcher extracted into their own partials
(`header_cart.html`, `language_switcher.html`) — one switcher implementation per
road instead of inline copies (`be846e91`).
- **Home page parity.** The Astro home page now renders the same hero and outcome
framework the Django road renders (`235a2fbf`).
- **Public contact fallback** uses the author address `operit.softwares@gmail.com`
in the newsletter service and the Astro contact form (`d5dc4577`), matching the
M0 identity change recorded in
`docs/plans/custom-platforms/webinars-accounts-language.md` §5.

### Added

- **Newsletter signup states** — busy, error and success are now part of the
shared response contract (`apps/pages/api.py`), the Django footer partial and the
Astro `Footer.astro`, so a failing signup no longer looks like a no-op
(`c025e909`).
- **Icon keys resolve to SVG path data** in card blocks
(`apps/content/icons.py`, `content_icons` templatetag). StreamField blocks can
carry a semantic key (`shield`, `chart`) instead of raw markup (`c17a5320`).
- **Cross-road text parity check** — `scripts/parity_check.py` (290 lines) and the
`make parity` target diff the text nodes of the Django and Astro roads, follow
the `/courses/` → `/webinars/` redirect chain and fail on drift (`1a879a8f`).
Run with both servers up; it is a manual gate, not yet wired into CI.
- **Middleware config failures are loud** — `Clients/configs/base/middlewares.py`
now raises instead of silently returning a broken middleware list, with tests
(`928ffbe3`).

### Removed

- The `ctc-research` and `operit-custom-platform` submodules and their gitlinks
(`0d480aa1`, `0911c9f2`); the workspace no longer tracks either tree.

### Verification

- `make parity` is the check for the changes above on any page pair; it needs
`make backend-dev` on `:8074` and `bun run dev` on `:3000`.
- This entry records the committed tree as inspected on 2026-11-23 (files and
the local `db.sqlite3`). The backend/frontend suites were **not** re-run for
this documentation pass.

### Known state after this pass

- `/webinars/` is the webinar library and `/courses/` 301s to it on both roads.
- `learning_course` holds **1** published webinar, so the catalog acceptance
criterion "≥ 3 published webinars" is still unmet.
- `content_pagetranslation` has **0** rows: page copy is still English-only.
- `ca_user_role` has **0** rows: roles are modelled but not enforced.

## 2026-11-18 - Language-aware product catalogue

### Fixed

- `/shop/` and `/apis/products/` no longer list a product twice when the
  catalogue carries translated variants. Rows are grouped by their canonical
  product (`detail_slug or slug`), the reader's language wins, and a product
  with no translation falls back to its English row — 9 rows became 5 English
  cards (and 4 Arabic + 1 fallback with `django_language=ar`).
- `/apis/products/` now defaults to the requested content language instead of
  returning every language at once; `?language=` still overrides it.
- `ShopPage.get_shop_items()` follows the active site language (`get_language()`),
  so the Django `/shop/` grid and the Astro shop island agree.

### Added

- `Product.catalog(language, rows=None)` — the single localisation/collapse
  step for the snippet catalogue.
- `ProductCatalogueLanguageTestCase` (4 tests): one row per product, requested
  language wins, English fallback, shop grid follows the site language.

### Verification

- `manage.py check` clean; `makemigrations --check` → no changes.
- `apps.pages.tests.ProductCatalogueLanguageTestCase` 4/4 OK.
- Live: `/apis/products/` 5 (en) / 5 (ar), `/apis/shop/` 5 with the Arabic
  cookie, `/shop/` 5 cards in both languages, no errors in the backend or
  Astro logs.

## 2026-08-11 - Active project closeout

### Changed

- Confirmed `Clients/landi/` as the canonical landing project after
  the former CMS-Fusion migration.
- Kept Astro 5, Tailwind 4, HTMX, Alpine.js, Django, and Wagtail as the active
  stack. No retired Next.js/FlyonUI plan was silently reintroduced.
- Reconciled the project README and canonical plan links with the current
  project boundary.
- Documented the project as a content-first rendering surface: Wagtail data,
  semantic Astro documents, and HTMX/Alpine progressive enhancement.

### Verification

- Backend checks and content tests remain the required gate before changing
  page/block contracts.
- Frontend `npm run check` and `npm run build` remain the required frontend
  gates.
- Docker and Traefik rollout remains a separate deployment gate and is not
  claimed complete by this documentation-only closeout.

## 2026-09-27 - Fragment contract, HTMX navigation, islands

### Added

- **Fragment contract** — a single declaration (`apps/handlers/fragments.py`,
  `FRAGMENTS` tuple of `FragmentSpec`) that owns every HTMX page fragment's
  name, model, slug, **args** (URL kwargs the endpoint consumes), **options**
  (swap target/swap/push-url/scroll/timeout) and **context** (guaranteed context
  keys + per-page extras). Fragments are resolved from the same shared context
  builder (`build_page_context`) on both roads — the PageHandler full document
  and the `/fragment/pages/<slug>/` endpoint — so they can never drift.
- **Fragment endpoint contract API** — `GET /apis/fragments/` publishes the
  contract payload (options, base context, per-fragment context keys, and a
  routes map that maps a public path to the fragment endpoint); the Astro shell
  renders its HTMX navigation attributes from this payload.
- **Fragment headers** — the fragment endpoint now echoes the contract options as
  `HX-Retarget` / `HX-Reswap` / `HX-Push-Url` / `X-Fusion-Fragment`, so a
  fragment swap never drifts from the declared swap contract.
- **Alternate views** — `?fragment=<name>` selects an alternate view over the
  same page (`?fragment=about_services` renders the consolidated /about/services/
  document from the ServicesPage model via `context_overrides`).
- **`{% hx_nav %}` template tag** — `apps/pages/templatetags/fusion_extras.py`,
  renders HTMX attributes for an internal page link from the same contract the
  frontend consumes; external links get nothing. Used in `header.html` (nav +
  dropdowns), `footer.html` (link columns) and the fallback link list.
- **Shared HTMX navigation runtime** — `fusion-js/modules/nav.ts` is a
  framework-agnostic module that builds HTMX attributes from a path fragment/path,
  detects fragment-navigable links, and installs a post-swap runtime that keeps
  the document title, active nav state, canonical URL and scroll in sync after a
  content-region swap. The Astro binding is `src/fusion/nav.ts`; the Django road
  mirrors the runtime inline in `pages/base.html`; the Django template tag drives
  the attributes.
- **`data-fusion-nav` marker** and `data-fusion-title` / `data-fusion-path` /
  `data-fusion-slug` / `data-fusion-fragment` on fragment roots so the client
  runtime can sync title, active state, canonical URL and fragment identity after
  a swap.
- **`#page-region` as the stable swap target** on both shells — `<main
  id="page-region" data-fusion-target="page-region">` in `Layout.astro` and
  `<main id="page-region">` in `pages/base.html`.
- **Global HTMX bootstrap on every page** — `Layout.astro` now loads the HTMX
  bootstrap on every page (navigation swaps on every page), with `HtmxBootstrap`
  remaining idempotent for pages that mount fragments directly.
- **`FUSION_FRAGMENTS` + `FUSION_SITE_NAME` settings** — the single place
  deployment-level swap options live, mirrored by the frontend and the
  fragment-contract payload.
- **`manage.py fragment_contract` / `--json` / `--check`** — print the contract,
  emit the same payload as `GET /apis/fragments/`, and validate the contract
  against the template tree (missing templates, duplicate names, detail fragments
  without `args`, pages without a public route). Wired into the backend `check`
  target, `make check`, `make contract` / `make contract-check`.
- **Island registry** — `src/islands/index.ts` + `src/islands/registry.ts` is the
  single place every page-level interactive component is listed: `render-mode`,
  `product-grid`, `product-language-filter`, `shop`, `magnetic`. Each island is a
  `IslandDefinition` with name, Alpine bind `data` key, `emits`, `listens` and a
  registration function; the runtime marks hydrated roots with
  `data-island-ready="true"` and dispatches `fusion:island:ready`, re-scanning
  after HTMX swaps and fragment navigations so a fragment-delivered island is
  observable exactly like a server-rendered one.
- **Island modules** — each island now lives in its own
  `src/islands/<name>.js` module (`render-mode`, `product-grid`,
  `product-language-filter`, `shop`, `magnetic`); the Astro `alpine.js` entrypoint
  is now a thin aggregator that installs plugins and calls `registerAll(Alpine)`.
- **Island `data-island="<name>"` markers** on Astro markup for the interactive
  islands (`ProductGrid.astro`, `RenderModeSwitch.astro`, `shop.astro`).
- **Island documentation** — `docs/fragments.md` (fragment contract: options / args /
  context, both roads, the contract payload, commands) and `docs/islands.md`
  (island architecture, the five islands, event contract, authoring a new island,
  tests).
- **Docs refreshed** — `AGENTS.md` and `README.md` rewritten to reflect the new
  fragment-contract island architecture: new tree, rendering contract, commands,
  fragment contract section, islands section, the docs/fragments + docs/islands
  references, and the `#fragment-contract #islands` tags.

### Verified

- `manage.py fragment_contract --check` is clean (20 fragments, every route
  resolvable, every template resolves, every detail fragment declares its args).
- Backend `apps.pages` tests pass (117/117), including the new
  `FragmentContractTestCase` (contract API, `HX-*` headers, `?fragment=` alternate
  view, `hx_nav` tag attributes, shared `#page-region` on both roads, subnav +
  breadcrumbs on both roads).
- Frontend `bun run check` passes (124 files, 0 errors).
- Existing storefront / ecomm behavior unchanged (shop island still hydrates from
  `/apis/shop/`, cart mutations still post to `/apis/ecomm/cart/` and
  `/apis/ecomm/checkout/`, cart badge still fires `fusion:cart-changed`).
- Fragment HTML/SSE roads still render the same content region both roads render
  (`/fragment/pages/<slug>/`, `Accept: text/event-stream`).
- django-fusion plugin integration unchanged (`core/registry.py` still publishes
  product-plugin capabilities to `django_fusion.plugins.plugins` via
  `register_plugin_specs`; `fragment_options()` wraps
  `django_fusion.plugins.plugins.detect(request)`).

### Not-yet-tested / next

- Frontend fragment-route / htmx-nav unit test (`frontend/tests/islands.test.mjs`
  observes the manifest; a contract/attributes test should be added).
- Playwright E2E for header/footer nav HTMX swaps + fragment navigation on the live
  stack.
- `magnetic` island is registered but not yet marked with `data-island` in markup.


## 2026-07-30 - Initial AHA landing slice

- Astro landing pages with Tailwind, HTMX, and Alpine.js.
- Django/Wagtail editable page models and seed content.
- django-fusion handlers and fragment rendering.
- Dark mode, skeleton loading, SEO metadata, and semantic header/footer.
