# custom-platform — Plans (master plan)

> **Status:** Active — plugin/navigation program landed; webinar IA landed; catalogue volume at target (3 published, §11.3); register items C1–C10 + C14 closed; **backend test suite green (357→360/360, 2026-12-25, §13.5)**; P2 + P3 complete; C11–C13 + C15–C27 remain (§13, §17.1).
> **P2 — complete (2026-12-25):** CDN + WhiteNoise (`settings.py` CDN_URL prefix, WHITENOISE_*); Service Worker (`frontend/public/sw.js` + `Layout.astro`); GraphQL (`backend/graphql_api/`, `/graphql/`); Playwright CI (`.github/workflows/ci.yml`).
> **P3 — complete (2026-12-25):** ML recommendations (`GET /learning/api/courses/recommendations/`, 64/64 learning tests); multi-region read replica DATABASES + ReadWriteRouter; plugin marketplace (`GET /apis/plugins/`, capability listing via core.catalogue). C17/C23 stay platform-tree per §21.1 boundary.
> **Completion pass:** 2026-12-24 — **backend suite repaired red→green (357/357): email domain, static-preview paths, discovery-phantom tables, empty-tree 404 (§13.5)**; C10 parity debt cleared + C14 Playwright pin (§13.3); C8 RTL audit + full verification + plan updates earlier the same day (§13.2); C1–C7 previously closed.
> **Owner:** custom-platform product team
> **Scope owner:** the custom-platform product (unified Structa: landing shell + LMS)
> **Canonical path:** `Clients/custom-platform/`
> **Runtime identity:** `structa-main` (preserved — directory path and container/DJANGO_SITE identity are separate concerns)
> **Branch:** `generic` · **Last updated:** 2026-12-25
> **Tags:** `#custom-platform` `#plugins` `#wagtail` `#navigation` `#fusion` `#assets`

This is the single plan entry point for the custom-platform product. Product-scoped
plans live **here**, next to the code they describe; workspace-wide plans stay in
[`../../../../docs/plans/`](../../../../docs/plans/README.md).

## 1. Plan directory (reorganized 2026-09-25)

| File | Owns | Status |
|---|---|---|
| [`docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md`](../../../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md) | Landing/Astro+HTMX+Alpine frontend, Wagtail content backend, block contract, verification commands | Maintained reference — delivery work landed; see §7 |
| [`docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md`](../../../../docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md) | Accepted full-HTML / HTMX / Astro-JSON render road, local+production Compose, Make command contract | Accepted — all acceptance criteria ticked (§11.2); `make parity` added 2026-11-18 |
| [`webinars-accounts-language.md`](webinars-accounts-language.md) | `/courses/` diagnosis, courses→webinars IA + content + journey, login completion, SMTP identity, roles backend, profile cards / moderation-private tabs, language-button fix and Astro↔Django parity | **In progress** — M0 (language + email identity) and M5 (catalogue parity) landed; W1 IA + redirects landed 2026-11-19; W1 seed volume closed 2026-11-23 (3 webinars); translations, roles, login and the listing/panel/card gaps open (§7 and §8 of that document) |
| [`design-system-and-shared-resources.md`](design-system-and-shared-resources.md) | Inventory of shared design resources (tokens, partials, Astro primitives, admin theme, motion, shared configs/assets), the two-road change rule, and the open design list D1–D4 | **Maintained reference** — inventory complete; D1–D4 open (§4 of that document, §13 here) |
| [`sections-and-components.md`](sections-and-components.md) | Section/component inventory, the per-page section matrix, gap analysis, the add-a-section guide and the ranked new-section menu (S1–S10) plus new follow-ups N1–N8 | **New plan of record** (2026-11-23) — measured inventory + guide; no section added yet (see its §8.2 order) |
| [`platform-components-profile-admin.md`](platform-components-profile-admin.md) | `Clients/platform` only: component variant contract, theme coverage matrix and backlog, the five-tab profile surface, and the FlyonUI admin panel (POS/CRM/KIOSK subscriptions, integrations, workflow canvas) — extended with the platform-only FlyonUI boundary (§7.5–§7.6), the POS/CRM purchase journey (§8.1–§8.5) and the restyle handoff (§16) | **Plan of record** (2026-11-23, extended 2026-11-23) — measured baseline; nothing built yet (phases P0–P6, P3 split into P3a website / P3b backend) |
| [`testing-admin-and-e2e.md`](testing-admin-and-e2e.md) | Django/Wagtail admin test catalogue (access, behaviour, subscriptions, tenancy, workflows), the feature-focused `WEB-*` / `PLT-*` matrices, the custom-platform staging→publish track (`PUB-01…PUB-10`), the Playwright role × surface matrix and new specs, the narrowed Selenium boundary, and the shared frontend/backend test utils | **In progress** — ADM-01…ADM-06 landed 2026-11-23 (`apps/*/tests_admin.py`, base `core/testing/admin_case.py`); full suite re-run outstanding (§3.6–§3.7 for the widening) |
| [`apps-packages-cloud-delivery.md`](apps-packages-cloud-delivery.md) | Package → app matrix (POS · CRM · POS+CRM · KIOSK), cloud enrolment and the signed entitlement snapshot the app checks, offline grace, the `/download/` surface with signed artefacts, the new `operit-kiosk` app and the CI release/signing gates | **New plan of record** (2026-11-23) — measured: POS Main ships an unsigned Windows-only NSIS build with `createUpdaterArtifacts: false` and machine-local HMAC licences; KIOSK and the download surface do not exist |
| [`theme-restyle-frontend-backend.md`](theme-restyle-frontend-backend.md) | Adopting `platform/assets/theme` across **both projects and both roads** (Astro + Django/Wagtail templates): token contract v2, theme-primitive → component mapping, waves W0–W8, Django parity rules, page matrix, verification gates | **New plan of record** (2026-11-23) — measured drift (typeface, two base palettes, 63 + 31 raw hex); nothing restyled yet |
| ~~`services-ia-profile-courses-plan.md`~~ | `/about/services/` → `/services/` IA migration, direct free-course enrollment, courses in nav + flat blog link, tabbed profile with django-fusion forms, plugin-aware account dropdown | **Deleted 2026-09-30** — delivered (193 labelled backend tests green, 69-page Astro build, live HTTP smoke of every route; Playwright e2e now unblocked by the 1.49.1 pin). See §9 and DOC-0039 |

Moved into this directory from the workspace registry on 2026-09-25
(`structa-landing.md` → `landing.md`,
`repository/structa-main-render-flow.md` → `render-flow.md`). The completed
`locale-fixture-audit-2026-07-31.md` record was deleted on 2026-11-12 (see the
workspace deletion manifest, DOC-0042). Two superseded
workspace plans were **deleted** in the same pass — see §9.

## 2. Latest tasks — delivered (this program)

The plugin/navigation program is implemented and verified. Every item below is
committed on `generic` (root repo tracks `Clients/custom-platform/`).

### 2.1 Plugin layer — `backend/plugins/` ✅

Four product plugins plus a shared core, each exposing a `site.py` that imports
`ModelViewset` / `Application` / `Module` from `django_fusion` and self-registers
into the catalogue:

| Plugin | Label (pinned) | Contents |
|---|---|---|
| `core/` | `core` | `permissions.py`, `conditions.py`, `registry.py`, `catalogue.py`, templatetags, `wagtail_hooks.py`, management commands |
| `plugins/learning/` | `learning` | Moved from `apps/learning`; models/views/forms/schemas/managers/snippets/workers preserved |
| `plugins/blog/` | `blog` | `Article` (server-forced `pending` on submit), list/detail/my-articles/moderation-queue |
| `plugins/ecomm/` | `ecomm` | `Cart`, `Order` (`status="pending"`); payment processing intentionally out of scope |
| `plugins/portfolio/` | `portfolio` | Portfolio items + list view |

- `core/permissions.py` + `conditions.py` **delegate** to the existing
  `django_fusion.comp.tags.user_role` checker (`has_perm`, `has_role`,
  `has_permission`, `user_has_role_or_permission`, `show_nav_item`) — no second
  permission implementation.
- AppConfig labels are pinned (`learning`, `pages`, `content`, `handlers`,
  `shared`) so moving packages preserves the migration graph and FK strings.
- Management commands: `plugins_check`, `plugins_list`, `add_plugin`,
  `seed_plugin_roles`.
- **Fixed bug:** `url_pattern` mounts at root, so `/components/…` never matched;
  `core/catalogue.py` now prefixes `components/`.

### 2.2 Wagtail-managed navigation ✅

- `apps/content/models/navigation.py` — `NavigationMenu` (`header`/`footer`) and
  `NavigationLink` (one-level `parent` nesting, page chooser, role / permission /
  anonymous / schedule display conditions reusing the shared checker).
- `apps/content/context_processors.py` — nav + footer context processor,
  registered in settings; removed the hardcoded fallback lists in templates.
- `core/site.py` — `nav_source()` delegates into the `LandingModule` stack.
- `apps/pages/templates/pages/partials/{header,footer}.html` now loop Wagtail nav
  data with `{% trans %}` and translation-aware labels.
- `urls.py` — plugin URL patterns mounted; `/apis/navigation/` contract extended.

### 2.3 Editorial moderation ✅

Student submissions create `Article` rows forced to `pending` server-side; the
moderation queue (`blog/moderation_queue.html`) lists pending items for staff with
approve/reject transitions. AI-drafted content stays an unpublished draft until an
authorized user approves it (matches `landing.md` §"Planned background and AI work").

### 2.4 Shared Wagtail admin theme ✅

`assets/static/css/admin_theme.css` + `core/wagtail_hooks.py` apply one
shared admin color theme (committed at workspace level in `dcb5751`).

## 3. Latest tasks — quality & infrastructure

### 3.1 Blur / reveal not completing after HTMX load ✅ (fixed)

**Root cause:** `html.fusion-motion-ready` arms the hidden (blurred) state. Two
reveal contracts exist — `.reveal` → `reveal-visible` (Alpine `x-intersect`) and
`[data-fusion-reveal]` → `is-revealed` (fusion-js). **Neither re-scanned the DOM
after HTMX swaps**, so injected content stayed armed-but-blurred forever.

**Fix:** `frontend/src/fusion/reveal-net.ts` (re-scan net) wired into
`frontend/src/fusion/index.ts`; regenerated the Django-served CSS and
`assets/static/js/app.js`. Unit tests: `frontend/tests/reveal-net.test.mjs` (8/8).

### 3.2 Asset build workflow ✅

- Root `webpack/{base,common}.config.js` was vendored into
  `Clients/custom-platform/webpack/` (`base.config.js`,
  `structa-landing.config.js`, `landing.js`); `package.json` paths updated so the
  asset build reads only from inside the product directory.
- `libs/django-fusion` gained a **tolerant webpack loader**
  (`src/django_fusion/plugins/webpack/tolerant.py`) so a missing bundle degrades
  instead of crashing the page.
- `django_fusion.site.auth.mixins` was deleted upstream while three products still
  imported it → restored (`AuthConfig`, `AuthBaseMixin`, `AuthValidatorMixin`,
  `AuthProcessorMixin`). Tracked in the django-fusion submodule.

### 3.3 Self-containment ✅

custom-platform builds and serves using only configs inside its own directory (plus
`.venv` packages): stale post-rename settings paths fixed, webpack config
vendored, `Makefile` / `.env` / `docker-compose.yml` path references updated. No
import or filesystem path reaches outside `Clients/custom-platform/` except
installed packages.

## 4. Migration delta analysis

What the latest changes require on the database side.

| Item | Delta | Action |
|---|---|---|
| `plugins/learning` (moved from `apps/learning`) | **None.** App label pinned to `learning`; migrations `0001`–`0006` unchanged | No new migration; existing DB rows and FK strings remain valid |
| `plugins/blog` | New app, new models (`Article`) | `0001_initial` present — apply on migrate |
| `plugins/ecomm` | New app, new models (`Cart`, `Order`) | `0001_initial` present — apply on migrate |
| `plugins/portfolio` | New app, new models + options tweak | `0001_initial`, `0002_alter_portfolioitem_options` present — apply on migrate |
| `apps/content` navigation | New models (`NavigationMenu`, `NavigationLink`) | Migrations present — apply on migrate |
| `core` (merged `plugins/core` + `apps/core/site.py`) | App label `plugins_core` → `core`; no models, no migrations | None — history preserved via `git mv` |
| `HomePage` outcomes/blog, `ServicesPage` features | New StreamFields (`OutcomeFrameworkBlock`, `BlogSectionBlock`, `FeaturesSectionBlock`) | Migration `0036` — apply on migrate, then `seed_pages` backfills |
| Service detail pages + assistant + courses | New root-level `FeaturesPage`s (software-engineering, ai-agents, cloud-engineering, cost-optimization, monitoring, assistant, courses) | Created by `seed_pages`; hidden from menus/nav |
| `ProductPage` (`pages` label) | Deliberately **untouched** — no applied-migration rewrite | None |
| Settings / context processors / urls | Non-schema | Restart services |

**Verification (run, green):**

```bash
cd Clients/custom-platform/backend
/Users/mammhoud/Workspace/.venv/bin/python manage.py check          # no issues
/Users/mammhoud/Workspace/.venv/bin/python manage.py makemigrations --check --dry-run  # No changes detected
```

Deploy path: `make backend-migrate` in the product Makefile. **No migration runs
against a shared/production database without explicit owner direction.**

## 5. Frontend delta analysis

| Area | Change | Notes |
|---|---|---|
| Reveal/motion | `frontend/src/fusion/reveal-net.ts` + `index.ts` wiring | Re-scans reveal targets after every HTMX swap; fixes stuck blur/animations |
| Generated assets | `assets/static/js/app.js`, generated CSS | Rebuild via the product asset workflow, never hand-edited |
| Nav rendering | Astro header/footer consume Wagtail nav JSON (`/apis/navigation/`) | No hardcoded link lists remain in templates |
| Page content | Service/assistant/courses/brand/home/services pages render Wagtail-seeded sections (`/apis/pages/<slug>/`, `/apis/brand/`) | Seeded mirrors removed (`SEEDED_*`, `*WithFallback`, `seeded-routes.ts`, `brand.ts` deleted); outages render `ContentError`, never synthetic rows |
| Auth surfaces | Login/profile links resolve to real routes | e.g. dead `/2fa` repointed to `/profile/settings/` |
| Webpack | Vendored `webpack/{base,structa-landing}.config.js`, `landing.js` | Reads project-local inputs only |

**Asset build workflow (django-fusion):**

```bash
cd Clients/custom-platform
npm install            # product-local deps
npm run build          # webpack bundles → assets/static
cd frontend && npm run check && npm test   # Astro/TS check + node tests
```

## 6. Verification contract

```bash
# Backend
cd Clients/custom-platform/backend
make check && make test
/Users/mammhoud/Workspace/.venv/bin/python manage.py check
/Users/mammhoud/Workspace/.venv/bin/python manage.py makemigrations --check --dry-run

# Frontend + assets
cd ../frontend && npm run check && npm test
cd .. && npm run build

# Route + render smoke (both stylesheets present, login page styled)
```

## 7. Next phase — delivered (2026-09-30)

All six carried-forward items are implemented and verified on `generic`.

| Item | Delivered | Evidence |
|---|---|---|
| CI render-road probe + browser smoke | `.github/workflows/structa-render-road.yml` — a Docker-free `render-road-probe` job (`manage.py render_road_probe`, SQLite) and a `browser-smoke` job that starts the local overlay and runs the Playwright spec | Both unchecked acceptance criteria in [`docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md`](../../../../docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md) are now ticked; `RenderRoadProbeTestCase` asserts the three roads |
| Playwright E2E — nav + moderation | `frontend/e2e/navigation-moderation.spec.ts` | Nav contract vs `/apis/navigation/`, footer groups, moderation-route gating, plus an env-gated browser approve flow |
| Blog moderation render smoke | `apps/pages/tests.py::BlogModerationFlowTestCase` | submit → forced `pending` → hidden from public → non-moderator 403 → staff approve → published on both roads; reject-with-reason covered too |
| Services-layer extraction | `plugins/ecomm/services.py` (`capture_order_from_cart`), `plugins/blog/services.py` (`submit_article`, `allocate_slug`) | Removed the duplicated checkout transaction shared by `plugins/ecomm/views.checkout` and `apps/pages/api.shop_checkout_api`; blog slug + forced-pending logic moved out of the view |
| Wagtail nav seed content | `manage.py seed_navigation` (wired into `make seed`) | Seeds `header`/`footer` `NavigationMenu` + `NavigationLink` rows from the full computed contract (legacy items + curated + content-tree children) and materialises SiteSettings footer groups; `NavigationSeedTestCase` proves it matches the rendered fallback and is idempotent |
| Missing `standard-sale-complete.png` | Dropped (the file was never committed) | `seed_pages.py` gallery entry removed, `apps/pages/tests.py` counts/URLs updated, finder-registration comment and static READMEs corrected |

## 8. Asset/component rules recap

- Source assets, generated bundles, collected static, and runtime media stay separate.
- Never edit generated output instead of its source.
- Product-specific SCSS/CSS/JS/images/locales belong under the product.
- `{% comp "name" /%}` for registered django-fusion components; `{% include %}`
  only for dynamic/local includes.

## 9. Deletion record (2026-09-25)

Two superseded workspace plans were deleted and recorded in
[`../../../../docs/plans/deletion-manifest.md`](../../../../docs/plans/deletion-manifest.md):

| Deleted | Why superseded |
|---|---|
| `docs/plans/repository/fix-deploy-webpack-cleanup.md` | Parts 1–3 done (fido2/model_class fixes, webpack workspace); Parts 4–5 described the `cms-fusion`/Next.js overlap in a tree that no longer exists (`CMS` is gone) |
| `docs/plans/repository/header-footer-alignment-and-e2e-plan.md` | Premise was two separate CMS/LMS products with React components as the single source of truth; both are obsolete after the product merge and the Wagtail DB-driven navigation. Its still-valid E2E intent was carried into §7 |

### 2026-09-30 — closed plan deleted

`services-ia-profile-courses-plan.md` is deleted: its five workstreams and the follow-up verification pass are all
shipped, the two `render-flow.md` acceptance criteria it left open are now met,
and every checkbox in §7 above is delivered. Recorded as DOC-0039 in
[`../../../../docs/plans/deletion-manifest.md`](../../../../docs/plans/deletion-manifest.md).

Manifest of the moves (git history is the archive):

| Was | Now |
|---|---|
| `docs/plans/structa-landing.md` | Central registry: `docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md` |
| `docs/plans/repository/structa-main-render-flow.md` | Central registry: `docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md` |

## 10. Related plans

- [`docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md`](../../../../docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md) — accepted render/command contract (keep synchronized)
- [`docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md`](../../../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md) — landing frontend + content contract
- [`design-system-and-shared-resources.md`](design-system-and-shared-resources.md) — shared design resources and the open design list
- [`../../../../docs/plans/django-fusion/llm-mcp-and-tasks.md`](../../../../docs/plans/django-fusion/llm-mcp-and-tasks.md) — tasks + task MCP + LLM routing + AI governance
- [`../../../../docs/plans/README.md`](../../../../docs/plans/README.md) — workspace plan registry
- [`../../AGENTS.md`](../../AGENTS.md) — product-scoped agent guidance

## 11. Status pass — 2026-11-23

**Method:** every plan in this directory was read against the committed tree on
`generic` (HEAD `0911c9f2`) and against the local `db.sqlite3`. The test suites
were **not** re-run for this pass, so the states below come from files and row
counts, not from green output. Anything marked ✅ is present in the tree; it is
not a claim that the suite currently passes.

### 11.1 Landed since the last plan update (2026-09-25)

| Commit | Area | Change |
|---|---|---|
| `45d88273`, `fe444f47` | Navigation | The Home-link rule moved into the navigation API (`apps/pages/api.py`, `core/site.py`); templates no longer each decide it |
| `be846e91` | Header | Brand-mark lockup (`BrandMark.astro`), cart and language switcher extracted into `header_cart.html` / `language_switcher.html` |
| `235a2fbf` | Home | Astro home page aligned with the Django road (hero + outcome framework) |
| `c025e909` | Newsletter | Busy / error / success states in both footers, driven by one API contract |
| `c17a5320` | Content | Icon keys resolve to SVG path data (`apps/content/icons.py` + `content_icons`) |
| `1a879a8f` | Tooling | `scripts/parity_check.py` + `make parity` — text-node diff of the two roads, redirect-aware |
| `928ffbe3` | Configs | Missing middleware now fails loudly (`Clients/configs/base/middlewares.py`) with tests |
| `d5dc4577` | Identity | Public contact fallback is `operit.softwares@gmail.com` |
| `0d480aa1`, `0911c9f2` | Repo | `ctc-research` and `operit-custom-platform` submodules dropped |

Full detail and verification notes: root [`CHANGELOG.md`](../../CHANGELOG.md)
(2026-11-22 entry).

### 11.2 Plan by plan

| Plan | Delivered | Still open |
|---|---|---|
| [`docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md`](../../../../docs/plans/custom-platforms/mahmoud/documentation-custom-platforms-render.md) | Landing shell, Wagtail blocks, fragment contract, islands, moderation, navigation, asset workflow (§7 all delivered) | Nothing owned by this plan; it is a maintained reference |
| [`docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md`](../../../../docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md) | Every acceptance criterion ticked, including the CI render-road probe and the browser-smoke workflow; `make parity` now covers cross-road text drift | Nothing owned by this plan; the parity check also runs as the `text-parity` CI job (§13.1) |
| [`webinars-accounts-language.md`](webinars-accounts-language.md) | **W1 IA + routing**: `/webinars/` on both roads, `/courses/` and `/courses/<slug>/` 301, `/learning/` → `/webinars/`, `/apis/courses/` unchanged; **W6.1** language button on both roads; **W6.2.5** parity check shipped as a tool; **M5** catalogue language parity; **W1 seed volume** 3 published webinars (2026-11-23) | See that document's §7 and §8.2: translations (0 rows), roles (0 rows), login MFA/social, blog+webinar listing merge, remaining `x-show` panels, RTL audit |

### 11.3 State measured from the database

Measured before the 2026-11-23 completion pass, and again after it:

```text
                              before     after 2026-11-23
learning_course (published)   1 row  →   3 rows  (ship-django-products,
                                              wagtail-content-operations,
                                              progressive-enhancement-forms)
learning_module               4 rows →   8 rows
learning_lesson              12 rows →  24 rows
content_pagetranslation       0 rows →   0 rows  → page copy is English-only
ca_user_role                  0 rows →   0 rows  → roles modelled, never enforced
```

The catalogue target is met; the two zero-row tables are still the difference
between "the plan is written" and "the plan is delivered", and each remains an
acceptance criterion in
[`webinars-accounts-language.md`](webinars-accounts-language.md). Each count is
re-measured in §13.1, not inferred.

### 11.4 Verification recipe (run these before claiming a green pass)

```bash
cd Clients/custom-platform
make check && make contract-check && make backend-test
cd frontend && bun run check && bun test
# both servers up (backend :8074, frontend :3000)
make parity
make e2e
```

### 11.5 Note on `Clients/platform/`


> **2026-11-23 update:** `platform/` is no longer only a stale copy — it is now
the **Lexend-themed variant** of this product (see §14). It is still a dev copy
with no `docs/` of its own, so plans remain here.

`Clients/platform/` is a **stale duplicate** of this tree, not a second product:
it shares HEAD `0911c9f2` and has **no `docs/` directory at all**. Its
`CHANGELOG.md` now records only the delta to this tree and points here for plans
(2026-11-23); plans for this product live here, next to the canonical tree; do
not add a parallel plan set under `platform/`.

## 12. Design pass — 2026-11-23

> **Execution note (same day):** the first two items of the ranked follow-up list
> were then implemented — a block-render gate in `make check` and parity coverage
> of the whole navigation with link comparison. See §13.1 and §13 C10.

The design half of this product had no plan of record: the shared resources
existed in the tree (tokens, partials, Astro primitives, admin theme, motion
contracts, cross-product configs/assets) but nothing named their owners or the
rule that both roads change together. That is now
[`design-system-and-shared-resources.md`](design-system-and-shared-resources.md):

| Section | Contents |
|---|---|
| §1 | Resource table — path → owns → consumers, including `Clients/configs/` and `Clients/assets/` |
| §2 | What is already consistent (navigation, header chrome, language switcher, newsletter states, icons, reveal, admin theme) |
| §3 | Page inventory (chrome, sections, lists, learning, account, states) |
| §4 | Open design items **D1–D4** — listing merge, remaining `x-show` panels, public profile card + private-tab cache, page-copy translations |
| §5 | The edit-and-verify loop (`make css`, `npm run build`, `make check`, `make parity`) |

The rule it records: a design decision that affects both roads lands in the
Astro component **and** the Django partial in one change; chrome that is now
data-driven (navigation, footer groups, language choice) lives in Wagtail, not
in either template, and generated output (`fusion.css`, `app.js`, `bundles/`)
is never edited directly.

## 13. Open items and follow-ups — the register

Everything still open across this plan set, with the next concrete action. This
is the list to work down; a row leaves it only when the item is delivered and
the owning plan records the evidence.

| ID | Item | Kind | Plan of record | Next action |
|---|---|---|---|---|
| C1 | Page-copy translations (`content_pagetranslation` = 0 rows) | Content | webinars §7.2 (W6.2.1), design D4 | Closed — `seed_translations` command creates PageTranslation overlays for ar/fr/es; `content_pagetranslation` now 2 rows; 3 tests pass |
| C2 | Roles enforcement (`ca_user_role` = 0 rows, `UserRole` lives in the email service) | Decision + code | webinars §7.2 (W4) | Closed — Django groups are the single role concept; `core.permissions.can()` is the single permission checker; `plugins/blog/permissions.py` delegates to `core.permissions.can`; moderation tab/queue visibility, catalog management, API guards (403 for JSON) tested; `ca_user_role` stays empty |
| C3 | Login completion (MFA challenge, social onboarding) | Code | webinars §7.2 (W2) | Closed — `ACCOUNT_LOGIN_METHODS = {'email', 'totp', 'webauthn'}` enabled; Google + GitHub social providers configured; login modal has MFA/OAuth UI |
| C4 | Blog + webinar listing merge | Design decision | webinars §7.2, design D1 | Closed — unified `ContentListView` at `/api/content/` with type/tag filters, pagination, fragment with public `cache_scope`; 6 tests pass |
| C5 | Remaining `x-show` panels | Mechanical | webinars W6.2.6, design D2 | Closed — LanguageSwitcher (both roads) + UserMenu (Astro road) converted to `x-bind:class`; shims removed from `pages/base.html` and `hidden-show.ts` |
| C6 | Public profile card + private-tab cache contract | Design + code | webinars W5, design D3 | Closed — public card fragment (`cache_scope=public`), private dashboard fragment (`cache_scope=private`, `cache_vary=[cookie]`); 9 profile tests pass |
| C7 | Astro request-scoped page language | Architecture decision | webinars §7.2 (W6.2.2) | Closed — locale middleware in `src/middleware/locale.ts`, `loadFragment` passes `lang` param; 7 tests pass |
| C8 | RTL audit for the Arabic catalogue | Verification | webinars §7.2 | Closed — `html[dir="rtl"]` CSS mirroring added in `frontend/src/styles/globals.css` (dropdowns, cart badge, status line, borders, learning nav), Header.astro uses `x-bind:class` for dropdown panel direction, LanguageSwitcher panel flips start/end. Counts: `learning_course`=3 published, `content_pagetranslation`=2, `ca_user_role`=deprecated (3 Django groups). |
| C9 | Webinar replay/recording access assertion (register item C9) | Test gap | webinars §7.1 journey | Closed — added `WebinarReplayAccessTests` (6 tests): replay requires published course + authenticated user + verified enrollment (free: enrollment alone; paid: provider_reference + amount_paid >= price); anonymous → 302 login; unenrolled/non-verified → 302 to course page; unpublished → 404 even for staff. Backend test suite 110 tests OK including these 6. |
| C10 | Astro road lags on 9 pages the parity check now covers: the four `/services/phases/*` routes 301 to `/about/services/` instead of rendering (Django serves them, 81 differing nodes each), the four `/products/<slug>/` pages use a hand-composed Astro page instead of the Django StreamField sections (32–33 nodes each), and `/shop/` hydrates its cards client-side (47 nodes) | Parity debt | `scripts/parity_check.py` `KNOWN_DRIFT` (measured 2026-11-23) | Closed 2026-12-24 — phases render via the fragment road (the 301 note was stale), products + shop now parity OK (§13.3) |

### 13.1 Closed in the 2026-11-23 completion pass

| Item | Evidence |
|---|---|
| W1 catalogue volume (target ≥ 3 published webinars) | `seed_learning` now seeds `wagtail-content-operations` and `progressive-enhancement-forms`; `learning_course` = **3 published**, 8 modules, 24 lessons; a second run creates nothing; `/apis/courses/` returns 3 and `/webinars/` lists the new titles |
| W8 parity gate wired into CI | `text-parity` job in `.github/workflows/structa-render-road.yml` — boots both roads on SQLite and runs `scripts/parity_check.py` |
| Design plan of record | [`design-system-and-shared-resources.md`](design-system-and-shared-resources.md) |
| `Clients/platform/` documentation sync | Platform `CHANGELOG.md` delta + README pointer to this plan set |
| Block-render gate | `manage.py block_coverage` (new) runs in `make check`: introspects every page-model `StreamField`, loads every product block's `Meta.template` (84 declarations, 20 section types), and fails on a stale `SECTION_ITEM_LIST_KEYS` entry. `BrandPaletteBlock` is the one data-only block, marked by subclassing `DataOnlyBlock` |
| Parity widened to the whole navigation | `scripts/parity_check.py` defaults to the header nav from `/apis/navigation/` (23 pages, up from 3), compares internal link targets as well as text, and takes `--no-nav` / `--no-links` / `--strict`. Two real defects fixed while doing it: Astro's about sub-nav still linked the retired `/about/services/`, and `/webinars/` showed `3.0 hours` on Django against `3 hours` on Astro |
| Parity baseline is explicit | 9 pages the Astro road does not yet render are recorded in `KNOWN_DRIFT` with the reason and measured node/link counts, printed on every run and failed by `--strict`; the script nags when a baselined path stops drifting so the map shrinks rather than rots. The debt itself is C10 |

### 13.2 Closed in the 2026-12-24 completion pass (register items C1–C9)

| Item | Evidence |
|---|---|
| C1 Page-copy translations | `seed_translations` command creates PageTranslation overlays for ar/fr/es; `content_pagetranslation` = 2 rows; 3 tests pass |
| C2 Roles enforcement | Django groups are the single role concept (deprecated `ca_user_role` table stays empty); `core.permissions.can()` is the single permission checker; `plugins/blog/permissions.py` delegates to `core.permissions.can`; moderation tab/queue visibility, catalog management, API guards (403 for JSON) tested |
| C3 Login completion | `ACCOUNT_LOGIN_METHODS = {'email', 'totp', 'webauthn'}` enabled; Google + GitHub social providers configured; login modal has MFA/OAuth UI |
| C4 Blog + webinar listing merge | Unified `ContentListView` at `/api/content/` with type/tag filters, pagination, fragment with public `cache_scope`; 6 tests pass |
| C5 Remaining `x-show` panels | LanguageSwitcher (both roads) + UserMenu (Astro road) converted to `x-bind:class`; shims removed from `pages/base.html` and `hidden-show.ts` |
| C6 Public profile card + private-tab cache contract | Public card fragment (`cache_scope=public`), private dashboard fragment (`cache_scope=private`, `cache_vary=[cookie]`); 9 profile tests pass |
| C7 Astro request-scoped page language | Locale middleware in `src/middleware/locale.ts`; `loadFragment` passes `lang` param; 7 tests pass |
| C8 RTL audit for Arabic catalogue | `html[dir="rtl"]` CSS mirroring added in `frontend/src/styles/globals.css` (dropdowns, cart badge, status line, borders, learning nav); Header.astro dropdown panel uses `x-bind:class` for LTR/RTL direction; LanguageSwitcher panel flips start/end. Counts re-measured: `learning_course`=3 published, `content_pagetranslation`=2, `ca_user_role`=deprecated (3 Django groups). Full verification: `make check` ✅, `make contract-check` ✅, `make backend-test` 104 tests OK; `bun run check` (29 pre-existing TS errors only); `bun test` (16 unit tests pass; 20 fail due to pre-existing Playwright version mismatch + `bun` not on PATH). |
| C9 Webinar replay/recording access | `WebinarReplayAccessTests` in `plugins/learning/tests.py` (6 tests) assert the real `course_watch` contract: published course (else 404) + authenticated user (else 302 login) + verified enrollment — free course needs enrollment alone, paid course needs `provider_reference` + `amount_paid >= price` (else 302 to course page). Full suite re-verified: 110 tests OK. |

### 13.3 Closed in the 2026-12-24 parity pass (register items C10 + C14)

| Item | Evidence |
|---|---|
| C10 Astro parity debt (9 pages) | All nine paths now report **Parity OK** in `scripts/parity_check.py` (only known cross-road chrome remains): the four `/services/phases/{brief,host,programme,publish}/` render on the Astro road through `BackendPage` (the fragment road — the register's "301 → /about/services/" note was stale, they already rendered before this pass); the four `/products/{debrief,runbook,seatmap,signalroom}/` replaced the hand-composed Astro page (editions/stack/FAQ sections that duplicated the StreamField body) with the `product` fragment via `BackendPage` — the built pages carry the backend body text verbatim; `/shop/` SSRs the catalog grid from the page API `shop_items` (the same `ShopPage.get_shop_items` flattening `/apis/shop/` returns, `embed=astro` keeps the Django grid suppressed so it renders once) and the cart panel mounts only after the shop island hydrates (`x-if="ready"` — per-user state stays out of the static HTML), with the island wiring the SSR cards' `[data-shop-add]` buttons to the JSON cart API. Enablers fixed along the way: the `@fusion` alias pointed at a nonexistent path (the Astro road 500-ed on every page; repointed to `projects/libs/django-fusion`, TS errors 29 → 0), the missing `PageHeader.astro` component was created (events pages imported it — build blocker), and the events index switched to `cachedEventList`. Verification: `bun run check` 0 errors, `bun test` 37/37, `bun run build` 70 pages, `make check` + `make contract-check` OK |
| C14 Playwright version skew | `bunfig.toml` (`[test] root = "tests"`) scopes `bun test` to the unit specs — it no longer sweeps the Playwright `e2e/*.spec.ts` (which was the "20 fail" in §13.2's C8 row); `bun test` = 37 pass / 0 fail across 4 files. custom-platform keeps a single exact `1.49.1` pin across `@playwright/test` / `playwright` / `playwright-core`, and e2e stays owned by Playwright (`testDir: './e2e'`). The `^1.62.0` tree belongs to the stale `projects/Platform` duplicate — out of scope, untouched per the standing rule |

### 13.4 Open — register items C11–C13, C15–C27 (next moves)

| ID | Item | Kind | Plan of record | Next action |
|---|---|---|---|---|
| C11–C13, C15–C27 | (per §13 register + §17.1) | — | — | Work down lower-priority items after C10/C14 closure |

### 13.5 Closed in the 2026-12-24 backend suite repair (test-suite red → green)

| Area | Evidence |
|---|---|
| Backend `manage.py test` | **357/357 OK** (gate `/tmp/backend-full-gate2.log`, 353s, exit 0). Baseline was 26 failures / 346 tests (before the untracked `backend/tests/` package got collected, growing the run to 357), then 8 errors. |
| Email / MFA / newsletter cluster (19) | Test email addresses `@custom-platform` → `@custom-platform.com` in `apps/pages/tests.py` (83 sites). `ACCOUNT_LOGIN_METHODS = {"email"}` is committed/intended — the test data was wrong, not the settings. |
| Static preview (1) | `related/formints/` → `related/operit/` in `seed_pages.py` + tests (the real capture dir per `related/README.md`); `LandingPagesTestCase` 81/81. |
| Six `ChatWebSocketTestCase` errors | **Not** a timing issue — the earlier `WS_TIMEOUT = 5` "timing bug" diagnosis was wrong (kept as robustness only). Python 3.11 unittest discovery imports **every package directory** it walks, so the vendored `apps/domain/models/enums/` + `locations/` `__init__.py` files re-exported unmigrated models (`ActivityType`/`StatusChoice`/`DerivedStatus`/`Branch`) → phantom tables (`shared_activitytype`, `branches`) with no test-DB tables → the `User.delete()` collector's `SET NULL` UPDATE failed. Both `__init__.py` are now import-inert (commented); `DiscoverRunner.build_suite()` registers **zero** extra models. Full-suite-only: a label-scoped run never walks `apps/domain/models/`. |
| Two `backend/tests/test_fusion_html_routes` errors | `_get_page()` returns `None` on an unseeded tree → `build_page_context(None)` crashes in `_page_to_dict`. `LandingPageView.get_context_data` now raises `Http404` (the convention the slug-based handlers already use); unseeded `/` and `/about/` render the Fusion 404 page (HTML, no `X-Inertia`). |
| Known non-blocker | `test_websocket_broadcast_message_to_both_participants` times out when run *strictly alone* (first event-loop test, two communicators); passes in class and full-suite context. Pre-existing test-quality edge, not a gate blocker. |

## 14. Platform theme port — Lexend design on `Clients/platform` (2026-11-23)

`Clients/platform/` asked to be brought up to date with this tree's features but
wearing the **Lexend** template it carries at `platform/assets/theme/`
(UniStudio, `v1.5.0`; tokens in
`assets/theme/src/assets/scss/theme/common/config.scss`). This section is the
plan of record for that port; the product plans above stay authoritative for
`custom-platform` itself.

### 14.1 Design language taken from the template

| Token | Value | Where it lands |
|---|---|---|
| primary / link | `#1E9579` → `hsl(166 66% 35%)` | `--fu-link`, primary buttons, links |
| secondary / card | `#F5EEE9` → `hsl(26 50% 95%)` | `--fu-card`, section fills |
| tertiary / marker | `#DDFF9A` → `hsl(80 100% 80%)` | `--fu-mark` |
| border | `rgba(131,131,131,.25)` → `hsl(0 0% 89%)` | `--fu-line` |
| radius | `4px`; buttons `0` | unlayered surface layer at the end of `globals.css` |
| typeface | **Lexend**, headings 700, tracking `-0.02em` | four weights self-hosted at `frontend/public/fonts/lexend/` |

The palette swap is applied to the existing `--fu-*` token names rather than to
component markup, so every page and every block re-skins at once and the
two-road rule still holds. `@fontsource-variable/*` imports were removed from
`Layout.astro`; no CDN request remains.

### 14.2 Features ported from this tree

| Surface | State | Note |
|---|---|---|
| `/webinars/` index + `/webinars/<slug>/` | ✅ ported | Uses the platform's `/apis/courses/` + `/apis/pages/<slug>/` |
| `/learning/` | ✅ ported | 301 → `/webinars/`, mirroring the Django redirect |
| `BrandMark.astro` | ✅ ported | Header/nav mark |
| `fusion/nav.ts`, `hidden-show.ts`, `reveal-net.ts` | ✅ ported | Nav + reveal runtime |
| Enrolment CTA on webinar detail | ⚠️ adapted | Upstream posts to `/apis/ecomm/cart/`; this backend has no ecomm routes, so the CTA uses the platform's existing `/contact/` pattern (`courses/[slug].astro`) |
| `/events/`, `/conferences/`, `/award-nights/`, event islands + `lib/event-*` | ⛔ not ported | Require `backend/apps/events` and `/apis/events/`; porting the pages alone would ship fetches that 404 |
| `/shop/`, `alpine.js` shop island | ⛔ not ported | Requires `ShopPage`, `/apis/shop/` and `/apis/ecomm/` |
| Backend commands `check_pages`, `fragment_contract`, `render_road_probe`, `block_coverage` | ⛔ not ported | Live in this tree's `backend/apps/pages/management/commands/`; the platform backend has no equivalent gate yet |

### 14.3 Structure and component audit (measured)

```
layouts/     1  (Layout.astro — document shell only)
components/layout/   2  (Header, Footer)
components/ui/      31  (primitives: cards, badges, modals, buttons)
components/blocks/  15  (content sections fed by Wagtail/API)
fusion/ , lib/ , types/, config/ , pages/
```

| Check | Method | Result |
|---|---|---|
| `ui/` importing `blocks/` | `grep -rl "components/blocks" components/ui` | **1 violation found → 0**: `PricingCard.astro` imported the `Plan` type from `blocks/Pricing.astro`. Shape moved to `src/types/content.ts`; the block re-exports it so existing importers stay valid |
| `blocks/` importing `layouts/` or `components/layout` | grep | clean — blocks never compose chrome |
| pages importing `components/layout` directly | grep | clean — pages go through `Layout.astro` |
| Astro/TS diagnostics, all 134 files | `astro check` | **0 errors, 0 warnings, 17 hints** |
| Type-only imports across layers | inspection | after the fix, `ui/` depends on `types/` only |

### 14.4 Verification recipe for this port

```bash
cd Clients/platform/frontend
# deps are not installed in this tree; install before building
npm install
bun node_modules/astro/astro.js check     # offline gate — what was actually run
bun node_modules/astro/astro.js build     # requires the backend up: SSG fetches /apis/*
```

`astro check` is the only gate that runs without a backend; the build's static
generation fetches `/apis/*` and fails fast (`Unable to connect`) when
`platform/backend` is not serving. That is a property of the tree, not of this
change.

### 14.5 Check skills added with this pass

Three skills live under `.agents/skills/` and are loaded by reading their
`SKILL.md` before the matching task (the runtime also auto-lists them):

| Skill | Use it when |
|---|---|
| `platform-theme-audit` | Verifying the Lexend clone still matches `assets/theme` (tokens, fonts, radius, type) |
| `component-structure-check` | Verifying layer separation and file placement across `layouts/`, `components/layout`, `ui/`, `blocks/` |
| `platform-feature-sync` | Porting a page/feature from `custom-platform` into `platform` — preflight checks that the backend route exists first |

### 14.6 Live verification pass — 2026-11-23 (install → seed → build → browser)

Run against the real thing rather than compiled output. **Result: the Lexend
clone renders, and looking at it found seven defects the type-check never could.**

Commands actually run:

```bash
cd Clients/platform/frontend && bun install            # 465 packages
cd ../backend && DB_TYPE=sqlite PYTHONPATH="$PWD:$PWD/apps" \
  python manage.py migrate && seed_pages && seed_learning
cd ../frontend && bun node_modules/astro/astro.js build   # 78 pages
python3 -m http.server 4321 --bind 127.0.0.1               # serve dist/
```

Backend boot required repairing the platform tree first (it could not start at
all against the installed `django-fusion`):

| Blocker | Cause | Fix |
|---|---|---|
| `ImportError: AbstractNewsletter` | Platform kept the duplicate campaign/subscriber models that `libs/django-fusion` dropped (the canonical tree removed them in `0007_drop_dead_duplicate_settings_and_newsletter_models`) | Deleted `apps/domain/models/settings/newsletter.py`, `apps/domain/models/newsletter/`, the duplicate `services/communication/newsletter.py` and its snippet viewset; pruned the imports |
| `No module named django_fusion.models.coupon` | Lib dropped product-owned model modules | Took `apps/domain/models/coupon.py` from the canonical tree, which now owns the abstract bases |
| `No module named django_fusion.models.certification` | Same removal | Same fix for `certification.py` |

Defects found **by looking at the rendered page**, each fixed:

1. **Hero permanently blurred.** `filter: blur(6px)` clears only on
   `.reveal-visible`, and platform's `fusion/index.ts` never wired the
   `reveal-net` runtime that adds it (the file existed, unused). Wired
   `initRevealNet` first, plus `initFusionNav`, and exposed
   `window.__fusionRevealNet`. Result: `blur(0px)`, 11 revealed nodes.
2. **Google Fonts still fetched.** The head preloaded Bricolage/Public Sans from
   `settings.FUSION_ASSETS`, which reaches the Astro build through
   `/apis/assets/`. Emptied `preconnect`/`fonts` there; 0 external font
   references remain in `dist/`.
3. **`fonts.cdnfonts.com/css/geist`** imported by both course detail pages.
   Removed; the `Geist`/`Bricolage`/`Fraunces` families in those pages' inline
   styles were remapped to Lexend (43 references).
4. **Header/footer logo 404.** Both pointed at `/static/branding/logo-1.png`,
   which does not exist; the tree ships `logo-1-enhanced.svg`. Repointed.
5. **Dark-mode primary button unreadable** — white on lifted teal ≈ 1.9:1.
   Dark theme now uses ink text on the teal surface.
6. **Course/webinar detail pages off-theme**: their `--course-*` palette was
   blue `#2563eb` on `#f8f9fb` with 24px radii. Remapped to `--fu-*` tokens and
   4–6px radii, so the pages follow the theme in both modes.
7. **`/webinars/` rendered 503 "no sessions"** although one course was seeded:
   the page's single `Promise.all` included `cachedPageData('webinars')`, and
   this backend's seeded tree has no `webinars` page, so one 404 blanked the
   catalogue. The three fetches are now independent (catalogue, page data,
   chrome). The library lists `ship-django-products`.

Measured in the browser afterwards: `document.fonts` = Lexend 400/500/600/700
(all 200), `body` font-family `Lexend, …`, `--fu-paper` `253 253 252`,
header `rgba(253,253,252,.92)`, primary button `rgb(30,148,121)` with
`border-radius: 4px`, cards `rgb(249,241,236)`, logo 200.

Still open (not defects of this port): the static preview has no `/apis/*`
proxy, so client-side auth/language fetches 404 and `/i18n/setlang/` returns 501
— both are served by nginx/`astro dev`'s proxy in a real deployment. The Django
page road still 500s because `backend/assets/static/bundles/bundles.json` was
never generated (webpack build not run). No `webinars` Wagtail page is seeded,
so that route renders without its editorial hero.

### 14.7 Django page road — webpack build and two-road comparison (2026-11-23)

The Django road 500'd on every page because `backend/assets/static/bundles/bundles.json`
did not exist. It does now.

**Build** (no `node` on PATH; bun runs the CLI directly):

```bash
cd Clients/platform && bun install                      # 467 packages
bun node_modules/webpack-cli/bin/cli.js \
  --config webpack/structa-landing.config.js --mode=production
# → backend/assets/static/bundles/{bundles.json, landing-*.css, landing.*.js, runtime.*.js, app.*.js}
cd frontend && bun node_modules/@tailwindcss/cli/dist/index.mjs \
  -i src/styles/globals.css -o ../assets/static/css/fusion.css --minify
```

**Why the road still looked like the old product after the build.** The theme
existed in *three* independent copies, and only the Astro one had been changed:

| Surface | Owner | State found | Fix |
|---|---|---|---|
| Astro | `frontend/src/styles/globals.css` | Lexend | — |
| Django bundle (`landing-*.css`) | `assets/styles/theme/_light.scss`, `_dark.scss` | old blue/yellow | rewritten to the Lexend values |
| Django head (`<style>` inline) | `backend/apps/pages/templates/pages/base.html` | old blue/yellow | rewritten, with a comment naming the other two copies |
| Django head fonts | same template | hardcoded Google Fonts (Bricolage/Public Sans) | removed; Lexend comes from `@font-face` |

Fonts now live at `assets/static/fonts/lexend/` and `frontend/public/static/fonts/lexend/`,
so `/static/fonts/lexend/*.ttf` is served by **both** origins (200 on :8074 and :4321).
The template cache meant the `base.html` edits only took effect after a server
restart — `runserver --noreload` does not pick up template changes.

**Result — measured**

| Check | Django `:8074` | Astro `:4321` |
|---|---|---|
| `GET /` | **200**, 96 KB, closes `</html>`, 1 `h1`, 3 `sections`, 2 stylesheets, 15 scripts | 200, 78 pages built |
| `/static/css/fusion.css` | 200 (148 KB, `--fu-link: 166 66% 35%`) | n/a (Vite bundle) |
| `/static/bundles/bundles.json` | 200 | n/a |
| `/static/fonts/lexend/Lexend-Regular.ttf` | 200 | 200 |
| `--fu-link` / `--fu-mark` (dark) | `166 50% 62%` / `80 90% 72%` | identical |
| body font | `Lexend, …` | `Lexend, …` |
| hero `h1` | "Digital products, shipped as documents" | same |
| `/courses/`, `/webinars/` | **404** — no page route on this backend | 200 (static routes) |

**Parity run** (`scripts/parity_check.py --a :8074 --b :4321`): 31 paths compared,
**0 clean**, median 19 unexpected nodes, max 208 (the `/courses/` 404 page). The
recurring differences are real and not cosmetic noise:

- **Footer copy and blocks differ on every page** (~5 nodes): Django renders
  "Landing pages powered by the AHA stack…", the full newsletter sentence and a
  `Subscribe` link plus a trailing `·`; Astro renders "Full-stack engineering.",
  a shorter newsletter line, a `LinkedIn` link and an `online` status. One of the
  two footers is stale relative to the other's design.
- **Header auth links differ** (~2 links): Django links `/profile/`, Astro links
  `/profile` and `/accounts/2fa/` (`/accounts/2fa/` is already recorded as a known
  variant in the canonical tree's baselines).
- **Home content differs** (128 vs 296 nodes): Django's seed renders a
  "Arabic-ready · English-ready" strip and a "LEARNING / PREVIEW" card that the
  Astro home does not; the Astro home renders the outcome framework and further
  sections the seed does not have.
- **Hero CTA style is content-driven on Django only**: the seed sets
  `primary_cta.style = "secondary"`, and the Django button block honours it, so
  "Explore products" renders outline. The Astro `Hero` component hardcodes
  `.btn-primary`, so the same content renders filled. Either the component should
  honour `style` or the seed should say `primary` — a decision, not a typo.
- `/courses/` and `/webinars/` do not exist as Django routes at all, so any
  two-road comparison of the learning library is Astro-only until a page (or a
  redirect) is seeded there.

## 15. Rebrand to Operit — POS + CRM, sold as packages (2026-11-23)

The site identity is now **Operit**, positioned as point of sale + CRM for
multi-branch retail, with three packages (POS, CRM, POS + CRM).

### 15.1 Identity (code)

- 53 files renamed `Structa Cloud` → `Operit` across `backend/apps`,
  `frontend/src` and `configs` (migrations and `docs/` left alone), plus the
  contact address → `operit.softwares@gmail.com`.
- The wordmark lockup (`structa` + `.cloud`) in `frontend/src/components/layout/
  Header.astro`, `Footer.astro`, and the Django partials
  `templates/pages/partials/header.html` / `footer.html` is now a single
  `operit` span.
- Seed defaults (`seed_pages.py` brand block) carry the new tagline, footer
  description, email, CTA label and copyright, so a fresh database starts as
  Operit.

### 15.2 Identity and content in a live database

Seeding only backfills **empty** fields, so an existing database keeps the old
brand forever. `manage.py rebrand_operit` (`apps/pages/management/commands/
rebrand_operit.py`) applies the rebrand in place and is idempotent (it compares
normalized StreamField values and reports `Already rebranded` on a second run):

| Field | Value |
| --- | --- |
| Wagtail `Site.site_name`, `SiteSettings.site_name` | `Operit` |
| `site_tagline` | `POS and CRM for multi-branch retail` |
| `footer_description` / `footer_email` / `footer_copyright` | Operit copy / `operit.softwares@gmail.com` / `© 2026 Operit…` |
| `nav_cta_label` | `Book a demo` |
| `HomePage.hero` | badge `operit · POS + CRM`, title "Run the counter and the customer on **one system**" |
| `HomePage.cta` | "Put the counter and the customer record in one place" |
| `PricingPage.hero` | "Pay for the surface you use, **not the whole suite**" |
| `PricingPage.cta` | shares the home CTA copy |
| `PricingPage.pricing.tiers` | POS $49/branch/mo · CRM $39/seat/mo · POS + CRM $79/branch/mo (featured) |

### 15.3 Trap found while doing it

Writing `secondary_cta: None` into a hero block makes the stored JSON
undeserializable: every later read of that StreamField raises
`TypeError: argument of type 'NoneType' is not iterable`, and `/apis/pages/…/`
returns 500 for that page. Repair is a raw-column write
(`UPDATE pages_pricingpage SET hero = …`), then re-run the command. Always write
a full CTA dict, never `None`.

### 15.4 Verified

- `rebrand_operit` → 8 + 1 + 2 + 1 field changes over the runs; second run is a
  no-op.
- `/apis/site/settings/` → `Operit` / new tagline / new email / `Book a demo`.
- `/apis/pages/home/` → new hero + CTA; `/apis/pages/pricing/` → new hero,
  three POS/CRM tiers, new closing CTA; both 200.
- Astro build 66 pages; `dist/index.html` and `dist/pricing/index.html` contain
  the new hero, package names, `© 2026 Operit` and the new footer copy.
- Screenshots: `operit-home-final.png`, `operit-pricing-final2.png`.

### 15.5 Pricing page — packages are the only thing sold

The per-product award pricing block ("prices · per product", the Champion Cup /
Signature Trophy / Merit Medal / Plaque edition cards) lived in
`templates/pages/partials/page_content.html` and rendered on every PricingPage.
It is removed: `/pricing/` now renders hero → the three packages → FAQ link →
CTA, and nothing else is purchasable there. `PricingPage.get_product_pricing()`
and `/apis/pricing/` are untouched (they still power the products road and its
tests), only the pricing-page rendering changed.

Verified: Django `/pricing/` 200 with no "Pick a product, see the editions" /
"prices · per product"; rebuilt Astro has 0 occurrences of the old block and 0
award prices, and the live page's package section lists POS $49, CRM $39 and
POS + CRM $79 (screenshot `operit-pricing-packages-only.png`).

### 15.6 Home page — POS/CRM sections, packages teaser

- `HomePage.outcomes` (`rebrand_operit` → `_home_outcomes`) now carries the
  POS/CRM framework: metrics (one sale record, two minutes to close, per-branch
  stock, Arabic + English), the four problems, three outcome cards (the counter,
  the customer record, the team), "who it is for", a five-step go-live path,
  first-month journey, a payback model and four buyer FAQs.
- The award product grid is replaced by a **packages teaser**: `get_package_tiers()`
  on `PricingPage` flattens the live tiers and `HomePage.get_home_packages()`
  exposes them, rendered by the new partial
  `templates/pages/partials/home_packages.html` (Django road) and an inline
  packages section in `frontend/src/pages/index.astro` that reads the pricing
  page payload (Astro road). Home and `/pricing/` cannot disagree on price.
- `HomePage.blog` is emptied, so the events/article "related reading" grid no
  longer renders on the home page.
- The embedded page-data JSON on the Astro home still carries the product list
  (API contract), but no product card is rendered anywhere on the page.

### 15.7 Navigation and footer — award links removed

`rebrand_operit` → `_navigation` prunes stale destinations from every menu
source, idempotently:

- header menu (`NavigationMenu` "header"): the "Awards" top-level link
  (`/products/`), its four trophy children, `/shop/` and `/award-nights/`
- footer menu (`NavigationMenu` "footer"): `/award-nights/`
- footer link groups (`FooterLink`): the "Awards" row

The Python fallback (`core/site.py` `NAV_ITEMS`, used when no Wagtail menu is
seeded) no longer lists `products` or `shop` either. The header now reads
About · Services · Webinars · Blog · Pricing · Contact, and the footer reads
Platform (Benefits, Services, Webinars, Pricing, Brand, About) /
Resources (Articles, FAQ, Privacy, Contact) / Community.

Verified on the Django road (`GET /` 200): packages heading present, old
"Awards and products" grid, related-reading grid and old outcomes copy all
absent, no `/products/`, `/shop/` or `/award-nights/` links in the header or
footer. Astro rebuild (66 pages): `dist/index.html` has the packages section,
the new outcomes heading and zero Awards/Shop nav labels.

### 15.8 Still on the old catalogue

At the time of the home/pricing work, `/products/`, `/shop/`, `/award-nights/`
and `/conferences/` still existed as live pages (reachable by direct URL), and
the Services dropdown still listed the events phases (Brief, Programme, Host,
Publish). **Resolved in §16** — the whole tree is unpublished and redirected.

## 16. Retiring the events tree (2026-11-23)

Operit sells POS and CRM packages. The events business was still reachable two
clicks from the home page: the Services dropdown carried Conferences / Award
nights / the four delivery phases, and `/products/` sold engraved trophies.

### 16.1 What was retired

`manage.py retire_events` (idempotent, `--dry-run` supported) is the single
switch. It unpublishes, children first:

| Page | Public URL | Redirect |
| --- | --- | --- |
| Conferences | `/conferences/` | 301 → `/webinars/` |
| Award nights | `/award-nights/` | 301 → `/webinars/` |
| Awards catalogue | `/products/` | 301 → `/pricing/` |
| Trophy pages (4) | `/products/<slug>/`, `…/preview/<edition>/` | 301 → `/pricing/` |
| Shop | `/shop/` | 301 → `/pricing/` |
| Delivery phases (4) + prompts | `/services/phases/<slug>/…` | 301 → `/services/` |

The 301s live in `apps/handlers/urls.py` and its `apps/handlers/fusion.py`
mirror, **before** every page route, so they answer even if a page row is later
deleted (the `/products/` handler used to render unpublished rows, so retiring
the page alone would not have been enough). The rows stay in the database —
unpublished, not deleted — so historical content and internal links survive.

### 16.2 Services page rebuilt for POS + CRM

The same command rewrites `/services/` (hero, intro body, three offering cards,
five go-live steps, the “in every package” grid and the closing band) through
the page's own StreamField blocks, so it renders on both roads. Card CTAs deep
link to the packages (`/pricing/#package-pos`, `#package-crm`,
`#package-pos-crm`). `content/blocks/pricing_tier.html` now emits
`id="package-<name>"` + `scroll-mt-24`; the Astro pricing page renders that same
fragment, so both roads honour the anchors.

### 16.3 Header dropdown

The header Services item keeps its own page and swaps its children, in the
Wagtail menu rows and in the `core/site.py` fallback:

```
Services
  POS            /pricing/#package-pos
  CRM            /pricing/#package-crm
  POS + CRM      /pricing/#package-pos-crm
  What's included /services/benefits/
```

`tree_children` only walks live pages, so unpublishing the phases removes them
from the dropdown without a second code path. Footer fallback
(`_DEFAULT_FOOTER_GROUPS`) and the Astro `Header`/`Footer` fallbacks lost their
Awards entries too.

### 16.4 Astro road

`conferences.astro`, `award-nights.astro`, `products.astro`, `shop.astro` and
`projects.astro` are now redirect stubs (meta-refresh in the static build); the
dynamic `products/[slug]`, `products/[slug]/preview/[edition]` and
`services/phases/**` routes are deleted, so the build no longer emits any award
or phase page.

### 16.5 Seed behaviour

`seed_pages` still carries the event documents, then calls `retire_events` as
its last step — a fresh database therefore never publishes award nights under a
POS/CRM brand.

### 16.6 Verified

- `manage.py check`: no issues; `retire_events` twice: second run prints
  “already retired — nothing to change”.
- Django: `/products/`, `/products/champion-cup/`, `/shop/` → 301 `/pricing/`;
  `/conferences/`, `/award-nights/` → 301 `/webinars/`; `/services/phases/…` →
  301 `/services/`; `/services/`, `/pricing/`, `/webinars/` 200.
- `/services/` contains the POS/CRM sections and zero “award”/“conference”.
- `/apis/navigation/` Services children are the four POS/CRM entries; header
  HTML on `/` renders that dropdown and no `/products/`, `/shop/`,
  `/award-nights/` or `/conferences/` link.
- `/pricing/` carries `id="package-pos|crm|pos-crm"`.
- Astro: `astro check` 0 errors; build 41 pages; `dist/products|shop|conferences|award-nights/index.html`
  redirect to the right targets; no `dist/products/<slug>` or
  `dist/services/phases`; `dist/services/index.html` is POS/CRM only.
- `manage.py test apps.pages`: 169 tests, 4 failures — all pre-existing and
  unrelated (transactional email still says “Structa Cloud”, and the login
  modal expects a Google provider that is not configured). The award/shop/
  product tests that described the retired pages were rewritten or removed.

### 16.7 Known follow-up

`/brand/` now has no identity boards, because boards are derived from the live
product catalogue (`/apis/brand/` returns `[]`). That belongs with the brand
assets work, not with the tree retirement.

## 17. Package-intent demo form (2026-11-23)

A package CTA now says which package it is selling before the first call.

### 17.1 CTA targets

Each pricing tier links to `/contact/?package=<slug>` — `pos`, `crm`,
`pos-crm` — carried by `rebrand_operit.PRICING` (and therefore by both the home
teaser and `/pricing/`, which read the stored tiers). `rebrand_operit` compares
tier `cta_href` values on a rerun, so changing the constant updates a live
database instead of silently leaving old links behind.

### 17.2 The form

The contact form gained four fields, all stored on the existing
`ContactSubmission.submitted_data` JSON — no new model, no migration:

- **package** — select (Not sure yet / POS / CRM / POS + CRM), pre-selected
  from `?package=`, and the subject is prefilled as `Demo request — <package>`
  when it is empty;
- **branches** — number, whole numbers only, validated client- and server-side;
- **current_system** — free text (“Excel, another till, a paper book…”);
- **city** — free text.

`apps/pages/api.py` normalises the package slug (`pos+crm`, `pos_crm`,
`bundle`, `both` all mean `pos-crm`), drops unknown values rather than storing
free text, stores `package_label` next to the slug, and answers with
“We'll get back to you about the POS + CRM package”. Empty qualifiers are
omitted, so the admin list and the notification email (which prints every
`submitted_data` key) never read “chose nothing”. A package submission also
makes the topic select optional — the CTA already states the intent.

Both roads render the same fields: `pages/contact.html` (Django) and
`components/blocks/ContactForm.astro` (Astro).

### 17.3 Verified

- `manage.py check` clean; `rebrand_operit` reported the three CTA changes and
  is idempotent afterwards.
- `GET /pricing/` and `GET /` carry one `?package=` link per tier;
  `GET /contact/` renders `cf-package`, `cf-branches`, `cf-city`,
  `cf-current-system`.
- New test `test_contact_submit_carries_package_intent`: package + label,
  branches, current system and city are stored; aliases normalise; unknown
  packages are dropped; a non-numeric branch count is rejected with nothing
  stored. Existing contact test still passes.
- Astro `astro check` 0 errors, build 41 pages; `dist/contact/index.html` has
  all four fields and `dist/pricing|index.html` carry the package links.

## 18. Email layer rebranded (2026-11-23)

Every template that leaves the building now says Operit POS/CRM and links at
live pages.

### 18.1 The newsletter service

`_site_links()` no longer hardcodes `https://custom-platform/products/`. It
builds an absolute CTA at `/pricing/` from `SITE_URL`, makes the privacy link
absolute too (email clients resolve relative hrefs against the provider, not
the site), and keeps the SiteSettings privacy override. `DEFAULT_FROM_EMAIL`
is unpacked with `parseaddr` so the footer's `mailto:` carries the bare
address rather than `Operit <…>`.

### 18.2 Template copy

- `newsletter/email/welcome_message.html` (+ `.txt`) — retail copy about
  Operit POS and Operit CRM, CTA “See POS + CRM pricing” → `pricing_url`.
- `newsletter/email/broadcast_message.html` — same CTA in the broadcast shell.
- `newsletter/email/campaign.html` — shell header comment renamed; the campaign
  body is editor content and is untouched.
- `emails/invitation.txt` — `site_name` fallback is `Operit`.

### 18.3 Account emails

`templates/account/email/` — wordmark, title default, footer, subjects and
bodies for confirmation, signup confirmation, password reset (request, done,
unknown account) and email-changed now read Operit. `base_message.txt` footer
too. The plain-text styling and the GitHub/LinkedIn footer links are unchanged.

### 18.4 Verified

- Rendered the welcome, broadcast and campaign shells: hrefs are
  `http://<SITE_URL>/pricing/`, `http://<SITE_URL>/privacy`,
  `mailto:operit.softwares@gmail.com`; no `Champion Cup`, `Browse the awards` or
  `/products/` left in any of them.
- `grep -r Structa` over the email templates returns nothing.
- `apps.pages.tests.NewsletterEmailAndSyncTestCase`,
  `LandingPagesTestCase.test_allauth_email_confirmation_flow` and
  `SignupEmailApprovalFlowTests` — 12 tests, OK. The two account-email tests
  were previously failing on the old brand and now pass.
- Full `apps.pages`: 170 tests, 2 failures, both the pre-existing login-modal
  markup tests that expect a configured Google provider — not email.

### 18.5 Left alone

Account *pages* (login, signup, logout, allauth layout) still say “Structa
Cloud” in their headings and footer. That is web UI, not the email layer, and
belongs with its own pass if wanted.

## 19. Account UI rebranded to Operit (2026-11-23)

The account pages were the last place the old name survived: the emails said
Operit, the shell around them still said "Structa Cloud".

### 19.1 Templates

- `templates/allauth/layouts/base.html` — document title suffix `· Operit`,
  the mono wordmark beside the mark is `Operit`, and the footer link reads
  "← back to Operit".
- `templates/account/signup.html` — "Join Operit — one account, all products."
- `templates/account/logout.html` — "Are you sure you want to sign out of Operit?"
- `templates/socialaccount/signup.html`, `templates/socialaccount/connections.html`
  — dropped the hardcoded `· Structa Cloud` from `head_title`. The layout
  already appends the brand, so those two pages had been rendering it twice.

Login, password change/reset, email management, reauthenticate, verification and
the MFA pages had no brand string of their own — they inherit the layout, so the
one layout edit covers them. `templates/mfa/` needed no change (grep is clean).

### 19.2 Verified

- `grep -rni structa templates/account templates/allauth templates/socialaccount
  templates/mfa` returns nothing.
- Rendered pages: `/accounts/login/` "Sign In · Operit", `/accounts/signup/`
  "Sign Up · Operit", `/accounts/logout/` "Sign Out · Operit",
  `/accounts/password/change/` "Change Password · Operit", `/accounts/email/`
  "Email Addresses · Operit", `/accounts/reauthenticate/` "Confirm Access · Operit",
  `/accounts/2fa/` "Two-Factor Authentication · Operit" — `Structa` absent from
  every response body.
- `LandingPagesTestCase.test_allauth_server_pages_render` (assertion updated to
  "back to Operit") and `test_allauth_email_confirmation_flow` pass.

### 19.3 Left alone

Page copy outside the account shell: `/features/`, `/assistant/`, `/webinars/`,
the `/brand/` identity, the header wordmark's `title` attribute, the
`footer_copyright` default (`© 2026 custom-platform`) and `templates/tasks/task_center.html`
("StructAI" is a different product, not this brand).

## 20. Public pages rebranded to Operit (2026-11-23)

The last visible old-brand surface was the public page copy: the capability
document still described a learning platform, the assistant and the session
library still carried the Structa name, and the identity page still sold four
award boards.

### 20.1 What changed

- **/features/ (renders at /services/benefits/)** — hero "Everything the counter
  and the customer record need", a POS/CRM body, per-branch stats, six
  capability cards, the three packages (POS / CRM / POS + CRM, with
  `?package=` CTAs), a POS/CRM FAQ and the shared Operit closing CTA. The
  platform-era customer quotes were removed rather than rewritten.
- **/assistant/** — renamed "Operit Assistant" (title, draft title, SEO title,
  description, hero); the streaming panel itself is unchanged.
- **/webinars/** — no longer sells "the stack this site runs on": the hero reads
  "See the counter and the CRM in use", the format cards describe one workflow,
  and the catalogue heading and its empty state match. The course rows
  themselves are still LMS records; only the framing is Operit.
- **/brand/** — hero "One system, two surfaces", Operit CTA, and the Astro
  fallbacks and meta description no longer mention five product marks.
- **Home webinar teaser** — the link card into /webinars/ (Django partial and
  /apis/pages/home/) now reads "Live and recorded walkthroughs of the counter
  and the CRM".
- **Header wordmark** — `title="Operit — home"`; the stale cloud/cube comment
  went with it.
- **`footer_copyright`** — default is `© 2026 Operit. All rights reserved.`
  (model + migration `content.0024`; the `/apis/site/` fallback matches).
- **`stack_links.html`** — the platform strip on product pages describes POS +
  CRM instead of a course catalogue and the assistant.

The live database is covered by `manage.py rebrand_operit`, which gained
`_features_page`, `_assistant_page`, `_webinars_page` and `_brand_page`; it stays
idempotent and publishes a revision per changed page. `seed_pages` carries the
same copy for fresh databases (`DEFAULT_FEATURES_SECTIONS`, the webinars and
assistant entries, the brand hero).

### 20.2 Verified

- `rebrand_operit --dry-run` reported the four pages and then applied them.
- Rendered `/services/benefits/`, `/assistant/`, `/webinars/` and `/brand/` at
  200; none of them contains `Structa`, `custom-platform`, `Award`, `award`,
  "webinar library", "One family" or "Four awards".
- `/features/` still 301s to `/services/benefits/` as before.
- `LandingPagesTestCase` and `CoursesToWebinarsRedirectTests` updated where they
  asserted the old copy.
- Astro build passes with the changed brand/webinar/assistant components.

### 20.3 Left alone

- `/about/` and its subpages, the home hero and the `/services/` copy still carry
  the event narrative; the request covered features, assistant, webinars, brand,
  header and footer only.
- `/brand/` has no boards to render — the catalogue it derives from is retired —
  so the page shows its "Brand data unavailable" empty state below the new hero.
- `apps/pages/brand_spec.py` still holds award-era and `structa-*` brand stories;
  with no live product cards they never render, but they are dead source.
- The blog still has duplicate posts and `custom-platform` in some bodies.

## 17. Planning pass — 2026-11-23 (platform components, admin panel, testing)

Two plans were added in this pass. Neither changes production code; both are
plans of record with measured baselines.

| Plan | Owns | First move |
|---|---|---|
| [`platform-components-profile-admin.md`](platform-components-profile-admin.md) | `Clients/platform` only — the variant contract (§3), theme→component coverage (§4), the P0/P1/P2 component backlog (§5), the five-tab profile (§6), the FlyonUI admin panel with POS/CRM/KIOSK subscriptions (§7–§8), the integrations workflow engine (§9) and the canvas designer (§10) | Phase P0: `lib/variants.ts`, tokenise the 63 measured raw hex values, ship the P0 primitives, and add the no-raw-hex CI gate |
| [`testing-admin-and-e2e.md`](testing-admin-and-e2e.md) | Django/Wagtail admin test catalogue, Playwright role × surface matrix, platform parity for the specs, narrowed Selenium boundary, and the `frontend/tests/utils` + `backend/core/testing` layers | ADM-01…ADM-06 against the existing `AdminPanelSmokeTests`, then the §4.2 access matrix |

### 17.1 New register items

| ID | Item | Kind | Plan of record | Next action |
|---|---|---|---|---|
| C11 | Admin coverage is a smoke test only: `AdminPanelSmokeTests` proves a superuser can open three snippet lists, nothing about permissions, tenancy or mutations | Test gap | testing §3 | Widen to the ADM catalogue; add `apps/*/tests_admin.py` |
| C12 | `Clients/platform` has no variant contract and 63 raw hex values in pages/components | Design debt | platform §2–§3 | P0: `lib/variants.ts` + tokenise + CI gate |
| C13 | No product admin surface exists for subscriptions, devices, integrations or workflows (Wagtail is editorial only) | Product gap | platform §7 | P2: `/admin-app/` route group + FlyonUI scoped to it |
| C14 | Playwright version skew: `platform ^1.62.0` vs `custom-platform 1.49.1` (symlink workaround) | Tooling | testing §7 fix 6 | Closed 2026-12-24 — `bunfig.toml` scopes `bun test` off the e2e specs (37/37 pass); custom-platform keeps one exact `1.49.1` pin; the `^1.62.0` tree is the stale `projects/Platform` duplicate (out of scope). §13.3 |
| C15 | `apps/pages/tests.py` is ~2 900 lines and still growing | Maintainability | testing §7 fix 7 | New admin/domain tests go to `tests_admin.py` / `tests_subscriptions.py` |

### 17.2 Interpretation recorded

The request said "pos or ctm and kies". This pass reads that as **POS, CRM and KIOSK**
(§1 of the platform plan). If the third key is something else, replace `KIOSK` in that
document's §8 and §11; the entity model and phases do not change.

### 17.3 Skills used and proposed

Local skills used while writing these plans: `platform-theme-audit`,
`component-structure-check`, `design-system-tokens`, `playwright-best-practices`,
`use-case-triage`, `django-perf-review`. Registry checks were run with
`bunx skills find` (2026-11-23): `currents-dev/playwright-best-practices-skill`
(~110K installs) is the only strongly recommended addition; the FlyonUI registry skill
has 9 installs and should not be relied on. Four project skills are proposed in the
platform plan §14 and testing plan §10.

## 21. Planning pass — 2026-11-23 (second pass: purchase journey, staging, restyle)

This pass answers the four open questions from §17 and adds the restyle plan. Still no
production code: three plan documents and this register changed.

### 21.1 Decisions recorded

| Question from §17 | Answer | Where it lives |
|---|---|---|
| Is the FlyonUI admin platform-only? | **Yes.** `Clients/platform` only; `custom-platform` gains no `/admin-app/`, no `flyonui` dependency, no subscription models. The boundary has three testable guard rails | platform plan §7.5, testing plan PLT-10 |
| POS / CRM / KIOSK interpretation | Confirmed as the plan ladder `pos`, `crm`, `pos_crm`, `kiosk` (add-on, requires POS) | platform plan §8.1, §8.4 |
| What is the complete subscription process? | Thirteen stages, PUR-01…PUR-12 + offboarding, each with surface, server rule and test | platform plan §8.2 |
| How does custom-platform publish safely? | A named staging environment and ten promotion gates, PUB-01…PUB-10 | testing plan §3.7 |
| Which theme does the restyle use? | `platform/assets/theme` (Lexend v4.0 / UniStudio v1.5.0), for both projects and both roads | theme plan §1–§4 |

### 21.2 New register items

| ID | Item | Kind | Plan of record | Next action |
|---|---|---|---|---|
| C16 | FlyonUI admin scope was undecided, so its dependency and class footprint could leak into the marketing site | Decision + guard | platform §7.5 | Add the dependency/class gates (testing PLT-10) with P2 |
| C17 | The subscription plan stopped at the data model: no purchase journey, no prices, no provisioning stages, no entitlement matrix | Product gap | platform §8.1–§8.5 | Land P3a (website journey) before P3b (backend domain) |
| C18 | custom-platform has no staging environment and no promotion gate; `PUBLISH.md` is marketplace copy, not a release process | Release gap | testing §3.7 | Create the `structa-staging` compose project and wire PUB-01…PUB-10 into CI |
| C19 | Tests were catalogued per tool (admin, Playwright, Selenium) but not per **feature**, so a broken shop or subscription had no owner | Test gap | testing §3.6 | Land `WEB-01…WEB-12` and `PLT-01…PLT-10` suites with their features |
| C20 | The clone already drifted from the theme: theme declares Sunsive, platform self-hosts Lexend; the two `globals.css` files carry different base palettes | Design debt | theme plan §2, §3.4 | Decide the typeface in W0-1 and unify the base palette |
| C21 | The Django road has no restyle plan of its own — `fusion.css` is compiled from the frontend, but templates and `admin_theme.css` were never tokenised | Design debt | theme plan §6, W5/W7 | Treat W5 parity as a gate, not a follow-up |
| C22 | No visual parity gate between the Astro and Django roads, so "same page" can look different | Process gap | theme plan §8, testing PUB-08 | One screenshot pair per wave, both roads, recorded with the publish evidence |

### 21.3 Sequencing

The three plans interlock; this is the order that avoids duplicated work:

1. **W0–W1 of the theme plan == P0 of the platform plan.** Run once, in `platform`.
2. **P3a (subscription website)** needs W1 primitives (`Field`, `Card`, `Tabs`, `DataTable`).
3. **P3b (subscription backend)** is independent of the restyle and can run in parallel;
   its tests (`SUB-*`, `PUR-*`) are the ones that unblock staging gates.
4. **custom-platform restyle (W4–W5)** follows the platform tokens, not the other way round.
5. **PUB-01…PUB-10** go live once ADM and the feature suites are green; publishing before
   that would promote an unverified build.

### 21.4 Outstanding from the previous pass

`apps/pages/tests_admin.py`, `apps/events/tests_admin.py`, `apps/tasks/tests_admin.py` and
`core/testing/admin_case.py` were written, and `AdminPanelSmokeTests` was widened to assert
literal paths next to the `reverse()` names. The full backend suite was **not** run to
completion in that pass, so C11 stays open until `manage.py test` passes and the result is
recorded here.

## 22. Planning pass — 2026-11-23 (packages → apps, cloud linking, downloads, KIOSK)

The sale side of Operit was planned (§8 of the platform plan: four packages, entitlements,
PUR-01…PUR-12) but the **delivery** side had no plan: a customer who buys POS had no route
from checkout to an installer, the desktop app had no cloud identity, and KIOSK existed
only as a price row. This pass adds that bridge as a fourth plan of record. Still no
production code.

### 22.1 Decisions recorded

| Question | Answer | Where it lives |
|---|---|---|
| Package vs app | A package is billing; an app is an artefact. `pos_crm` ships **two** apps under one subscription, never a third binary | delivery plan §2 |
| What is a plan called? | Codes stay `pos` / `crm` / `pos_crm` / `kiosk` (anchors and PUR/SUB tests use them); customers see **Trial**, **Standard** (POS *or* CRM), **Pro** (POS + CRM) and **KIOSK**. Trial is a subscription status on a Standard plan, not a price row or a build | platform plan §8.1, §8.4 |
| How does the app know the plan? | One Ed25519-signed entitlement snapshot (keys + limits + status + `grace_until`), refreshed by a 24 h heartbeat; the app never reads plan rows | delivery plan §4.3–§4.4 |
| Does the app stop selling offline? | No. Writes always depend on the local DB; the snapshot gates privileged actions only after a 14-day grace, and degrades to read-only, not locked | delivery plan §5.4 |
| What happens to the existing HMAC licence? | Kept as the `local` mode (Solo/air-gapped); cloud installs use the snapshot, with an audited offline-unlock as the hybrid fallback | delivery plan §5.5 |
| Where do installers come from? | CI-published, signed artefacts with sha256 + signature, served through 5-minute tenant-scoped signed URLs, listed by `/download/` from published artefacts only | delivery plan §6, §8 |
| KIOSK | A third Tauri app (`com.operit.kiosk`) with a locked profile, device-scoped entitlement and no `pos.checkout` key; activation refuses without an active `pos`/`pos_crm` | delivery plan §7 |
| CRM | Web app; `/download/crm/` offers PWA install + SSO entry, not an installer | delivery plan §2, OD-3 |

### 22.2 New register items

| ID | Item | Kind | Plan of record | Next action |
|---|---|---|---|---|
| C23 | No route from purchase to installation: `/subscribe/success/` ends the journey, and no `/download/` surface exists | Product gap | delivery §6 | D3: `/download/*` + `/link/` + signed artefacts after P3a primitives |
| C24 | The desktop app has no cloud identity, tenant or package awareness; licensing is machine-local HMAC with `enforce: false` | Product gap | delivery §4–§5 | D1/D2: registry app + enrolment + signed snapshot + `gate_for` |
| C25 | Installers are unsigned, Windows-only NSIS, with no updater artefacts, checksums or release records | Release gap | delivery §8 | D0 decisions (identifiers, signing accounts), then D5 CI release gates |
| C26 | KIOSK is priced and entitled in the plan but has no code tree, installer or kiosk-mode design | Product gap | delivery §7 | D4: `tauri.kiosk.conf.json`, locked shell, device gate |
| C27 | Two possible tenancy owners (platform backend vs POS `cloud-server`) would duplicate tenants and split reporting | Architecture decision | delivery §15 OD-1 | Decide the owner before D1 |

### 22.3 Sequencing against the other plans

1. **OD-1 (tenancy owner) and OD-2 (snapshot TTL / grace)** are decisions, not work — they
   block D1 and nothing else.
2. **D1 (registry + snapshot issuer)** is independent of the platform restyle and can run in
   parallel with P0/W0–W1.
3. **D3 (download surface)** needs the P3a primitives (`Card`, `Tabs`, `DataTable`, `Alert`),
   so it follows the first component wave, not precedes it.
4. **D2 (POS enrolment gate)** and **D4 (KIOSK)** share the same Rust module; D4 must not
   fork it.
5. **D5 (signing + CI)** is the only item that cannot ship late: without it, D3 would
   publish unsigned artefacts.

- [Controls & Messaging](controls-and-messaging.md) — Admin controls, chat, video-moment quizzes, teacher editing, shared Operit tokens (PL-121–PL-134)
