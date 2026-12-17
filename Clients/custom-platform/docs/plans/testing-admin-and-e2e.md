# Testing plan — Django/Wagtail admin, Selenium, Playwright and the shared test utils

> **Status:** Plan of record (2026-11-23), extended 2026-11-23 with the feature-focused
> matrices (§3.6), the custom-platform staging→publish track (§3.7) and the both-projects
> widening in §9. Extends, does not replace, the harness that already ships (Playwright
> suite + Selenium smoke + backend `TestCase`s).
> **Owner:** platform + custom-platform engineering
> **Scope:** backend admin coverage for both products; browser coverage for both roads;
> the util layer both suites need. Admin **panel** product work lives in
> [`platform-components-profile-admin.md`](platform-components-profile-admin.md).
> **Tags:** `#testing` `#playwright` `#selenium` `#django` `#admin` `#auth`

---

## 1. What exists today (measured 2026-11-23)

### custom-platform

| Layer | Location | State |
|---|---|---|
| Playwright config | `frontend/playwright.config.ts` | `testDir ./e2e`, serialized (`workers: 1`, `fullyParallel: false`), `retries: 1`, 30 s test / 10 s expect, HTML + list reporters, `globalSetup: ./e2e/global-setup.ts` |
| Seeded identities | same config | `E2E_USER_EMAIL` (`e2e-playwright@…`, random per-run password) and `E2E_MODERATOR_EMAIL` (shares the password); `globalSetup` seeds/refreshes both |
| Specs | `frontend/e2e/` | **16**: `auth-pages`, `auth-profile-blog`, `backend`, `events`, `i18n`, `learning`, `login-smoke`, `navigation-moderation`, `outcomes`, `pages`, `profile-cart-orders`, `reveal-cards`, `reveal`, `site`, `tasks` + `global-setup.ts` |
| Node unit tests | `frontend/tests/` | `islands`, `reveal-net`, `reveal-specificity`, `section-placement`; loaded through `tests/loader.mjs` |
| Selenium smoke | `frontend/tests/learning-e2e.py` | One script, `npm run test:e2e`; asserts the deployed learning flow through a real browser |
| Backend tests | `backend/core/tests.py`, `backend/plugins/{core,learning,ecomm}/tests*.py`, `backend/apps/pages/tests.py` (+ `tests_invite.py`), `backend/apps/domain/tests_profile.py` | unittest `TestCase`s; Wagtail admin already has one smoke class |
| Existing admin coverage | `apps/pages/tests.py` `AdminPanelSmokeTests`, plus `apps/pages/tests_admin.py`, `apps/events/tests_admin.py`, `apps/tasks/tests_admin.py`, base class `core/testing/admin_case.py` | **ADM-01…ADM-06 landed 2026-11-23.** Anonymous → login redirect, non-staff refused on every registry URL, view-only staff 200/403, superuser sweep over `admin.site._registry`, support-role POST/delete 403. `AdminPanelSmokeTests` now asserts `reverse()` **and** the literal path for the dashboard, three snippet lists and the broadcast page. **The full backend suite has not been re-run since these files landed** — run §8 before treating this row as green. |

### platform

| Layer | Location | State |
|---|---|---|
| Playwright config | `frontend/playwright.config.ts` | Present |
| Specs | `frontend/e2e/` | **11**: `auth-profile-blog`, `backend`, `i18n`, `learning`, `login-smoke`, `outcomes`, `pages`, `reveal-cards`, `reveal`, `site`, `tasks` |
| Node unit tests | `frontend/tests/` | `reveal-specificity`, `section-placement` |
| Selenium smoke | `frontend/tests/learning-e2e.py` | Same script shape as custom-platform |
| Backend tests | `platform/backend/**` | Inherits the custom-platform app layout; **no admin-panel or subscription tests yet** |

### Gaps this plan closes

1. Admin coverage is a **smoke** (staff can open three pages), not a permission matrix.
2. No test asserts **tenant isolation** or **entitlement enforcement**.
3. Selenium and Playwright overlap on the learning flow with different assertions.
4. No shared selector/fixture layer; specs repeat login and seed logic.
5. Platform has no admin/subscription specs at all (the product does not exist yet).
6. `reverse()`-name assertions in admin tests are the most brittle part of the suite
   (Wagtail renames break them); they should be backed by URL-path assertions too.

---

## 2. Test pyramid and ownership

| Layer | Tool | Owns | Budget |
|---|---|---|---|
| Unit | `node --test` / Django `SimpleTestCase` | pure functions, validators, variant maps, workflow graph validation | < 5 s each suite |
| Integration | Django `TestCase` + `Client` | admin permissions, state machines, entitlement math, API contracts, tenant isolation | < 90 s |
| Browser (E2E) | Playwright | real navigation, auth flows, admin CRUD, canvas interaction, RTL, failure states | < 8 min serial |
| Browser smoke (deploy) | Selenium | one end-to-end path on a deployed origin, asset/proxy/console sanity | < 60 s |

Rule: if a behaviour can be proven with `Client` and the ORM, it does **not** get a
browser test. Browser tests exist for things that only break in a browser: cookies,
redirects, hydration, focus, layout, HTMX swaps.

---

## 3. Django admin test catalogue

Each row is a test class in `backend/apps/<app>/tests_admin.py` (new file per app, so the
existing 2 900-line `pages/tests.py` stops growing).

### 3.1 Access and permissions

| ID | Test | Assertion |
|---|---|---|
| ADM-01 | `AnonymousIsRedirectedTest` | `GET /admin/` → 302 to login; `/admin-app/` equivalent → 401/302 |
| ADM-02 | `NonStaffForbiddenTest` | Authenticated non-staff → 403 on every admin URL in the registry |
| ADM-03 | `StaffReadOnlyTest` | Staff with view-only permission: changelist 200, add/change 403 |
| ADM-04 | `SuperuserCanReachEveryRegisteredModelTest` | Iterate `admin.site._registry`; every changelist returns 200 |
| ADM-05 | `WagtailAdminSmokeTest` | Keep and widen `AdminPanelSmokeTests`: dashboard + every snippet list by **both** `reverse()` and literal path |
| ADM-06 | `SupportRoleCannotMutateTest` | Support role: read 200, POST 403 (the admin panel's UC-5) |

### 3.2 Admin behaviour

| ID | Test | Assertion |
|---|---|---|
| ADM-10 | `ChangelistFiltersTest` | Every declared `list_filter` renders and narrows the queryset |
| ADM-11 | `SearchFieldsTest` | `?q=` returns the expected rows for each `search_fields` entry |
| ADM-12 | `AdminActionsTest` | Each `@admin.action` changes exactly its target rows and writes an audit row |
| ADM-13 | `InlineFormsetValidationTest` | Invalid inline blocks the parent save with a visible error |
| ADM-14 | `OrderingAndPaginationTest` | 250 rows → 100 per page, stable ordering, page 3 reachable |
| ADM-15 | `ExportTest` | CSV export has the declared columns and the filtered row count |

### 3.3 Domain: subscriptions and entitlements (platform)

| ID | Test | Assertion |
|---|---|---|
| SUB-01 | `TrialToActiveTest` | trial → active sets period dates and one `SubscriptionEvent` |
| SUB-02 | `CancelAtPeriodEndTest` | `canceling` keeps entitlements until period end, then `canceled` |
| SUB-03 | `DunningSuspensionTest` | failed payment → `past_due`; exhausted retries → `suspended`; payment → `active` |
| SUB-04 | `IllegalTransitionTest` | `canceled → active` without a new subscription raises |
| SUB-05 | `SeatLimitTest` | assigning seat N+1 is rejected server-side for each plan code |
| SUB-06 | `EntitlementCheckTest` | entitlement helper returns the plan's limits; a suspended tenant is denied |
| SUB-07 | `ProrationTest` | mid-period upgrade charges the documented prorated amount |

### 3.4 Tenancy and isolation

| ID | Test | Assertion |
|---|---|---|
| TEN-01 | `TenantScopedQuerysetTest` | Tenant A's staff sees only A's rows in every admin list |
| TEN-02 | `CrossTenantDetailForbiddenTest` | Tenant A requesting B's object id → 404, not 403 (no existence leak) |
| TEN-03 | `PublicSchemaAdminTest` | Superuser in the public schema can see all tenants; tenant admin cannot |

### 3.5 Integrations and workflows (platform)

| ID | Test | Assertion |
|---|---|---|
| WF-01 | `GraphValidationTest` | cycles, orphan nodes, unknown connector/action each rejected with a field error |
| WF-02 | `RunIdempotencyTest` | replaying the same `run_id + step_id` does not double-apply |
| WF-03 | `RetryThenDeadLetterTest` | 5 failures → dead-letter row with payload |
| WF-04 | `SecretNotSerialisedTest` | canvas JSON never contains a secret value |

---

### 3.6 Feature-focused suites — both projects

The ADM catalogue above proves *access*. These are the tests that prove the **features**
ship, split by project so neither suite becomes a catch-all. Counts are targets for the
first landing, not aspirations.

**custom-platform — website features (`WEB-*`)**

| ID | Feature | Suite | Key assertion | Target |
|---|---|---|---|---|
| WEB-01 | Fragment contract, both roads | `apps/pages/tests.py::FragmentContractTestCase` + `frontend/tests/` | `contract --check` green; `HX-*` headers; `?fragment=` alternate view; Astro attributes match the payload | 1 backend class + 1 unit |
| WEB-02 | Webinars catalogue & detail | backend + `e2e/learning.spec.ts` | 3 published courses listed, detail renders, enroll → dashboard, signed-out redirect | 8 integration, 4 e2e |
| WEB-03 | Shop / ecomm | backend + `e2e/shop-*.spec.ts` | cart add → quantity → checkout order row; empty cart state; plugin disabled → 404 | 6 integration, 3 e2e |
| WEB-04 | Blog submit → moderation | backend + `e2e/auth-profile-blog.spec.ts` | submit forces `pending`; moderator publishes; non-moderator 403 | 5 integration |
| WEB-05 | Events & ticketing | `apps/events/tests*.py` + `e2e/events.spec.ts` | registration holds a seat; capacity → waitlist; cancel → refunded row | 8 integration, 3 e2e |
| WEB-06 | i18n / RTL | `e2e/i18n.spec.ts` | `?lang=ar` → `dir="rtl"`, translated hero, no horizontal overflow at 360 px | 4 e2e |
| WEB-07 | Auth (allauth + MFA) | `e2e/auth-*.spec.ts`, `e2e/login-smoke.spec.ts` | signup → verify → login, reset, TOTP enrol, session logout | 6 e2e |
| WEB-08 | Profile & tabs | `e2e/profile-*.spec.ts` + `domain/tests_profile.py` | every tab loads signed-out with CTA, signed-in with own data, deep link survives refresh | 5 e2e |
| WEB-09 | Newsletter / contact fragments | `apps/pages/tests.py` | JSON + HTMX fragment paths, broker-down fallback mail | 4 integration |
| WEB-10 | Task centre | `apps/pages/tests.py` | authenticated render, status filter, executed task visible | 2 integration |
| WEB-11 | Redirects & SEO | `apps/pages/tests.py`, `e2e/site.spec.ts` | `/courses/*` 301, `/features/` 301, sitemap includes published pages only | 3 integration |
| WEB-12 | Asset pipeline | `make css` + build | `fusion.css` regenerated, no raw hex in components, Tailwind classes used by templates are emitted | 1 gate |

**platform — product features (`PLT-*`)**

| ID | Feature | Suite | Key assertion | Target |
|---|---|---|---|---|
| PLT-01 | Plans & pricing matrix | backend + `e2e/pricing.spec.ts` | four plan codes from active versions; annual = 10 months; archived → 410 | 5 integration, 3 e2e |
| PLT-02 | Purchase journey (PUR-01…PUR-12) | `tests_subscriptions.py` + `e2e/subscription-lifecycle.spec.ts` | trial → checkout → active → provision, each stage once | 12 integration, 6 e2e |
| PLT-03 | Entitlement gating (SUB-06) | backend | `can()`/`limit()` per plan; suspended denied; UI never decides | 6 integration |
| PLT-04 | Admin workspace access (§4.2 matrix, `/admin-app/`) | `e2e/admin-access.spec.ts` | anonymous redirect, user/moderator 403, staff dashboard, tenant scoping | 6 e2e |
| PLT-05 | Admin subscriptions workspace (§7.6 panes) | `e2e/admin-subscriptions.spec.ts` | six panes, filters narrow rows, plan-version create, retry charge writes audit | 5 e2e |
| PLT-06 | Profile tabs (five) | `e2e/profile-tabs.spec.ts`, `profile-billing.spec.ts` | tab persists, cancel confirm keyboard-only, invoice money format | 6 e2e |
| PLT-07 | Workflow canvas (WF-01…WF-04) | `tests_workflows.py` + `e2e/admin-canvas.spec.ts` | round-trip JSON, cycle rejected, drag+save+reload identical | 4 integration, 3 e2e |
| PLT-08 | Integrations connectors | backend + `e2e/admin-integrations.spec.ts` | connector registry, failure dead-letters, no secret in payload | 5 integration, 2 e2e |
| PLT-09 | Tenant & device fleet | `tests_tenancy.py` + `e2e/admin-tenants.spec.ts` | A cannot see B (404 not 403), seat/device N+1 rejected | 6 integration |
| PLT-10 | FlyonUI boundary | CI script | `flyonui` only in `platform/frontend`; zero FlyonUI classes in public HTML | 1 gate |

Rule kept from §2: a behaviour provable with `Client` + ORM gets no browser test. The e2e
column is only for redirects, cookies, hydration, drag and layout.

### 3.7 custom-platform — staging → publish

Publishing without a staging gate is how a red suite reaches a storefront. This track makes
staging a named environment with the same shape as production and one promotion gate.

**Environment**

| Item | Value |
|---|---|
| Compose project | `COMPOSE_PROJECT_NAME=structa-staging` (separate volumes, same images) |
| Host ports | `18074` backend / `13000` frontend (already in `docker-compose.override.yml`) |
| Settings | `DJANGO_DEBUG=0`, `ALLOWED_HOSTS=staging.custom-platform`, same `FUSION_RENDER_FIRST` as prod |
| Data | `make backend-migrate` + `make backend-seed`; a `staging-smoke` superuser seeded from env, never a prod account |
| Access | `noindex, nofollow`; basic auth for humans, a dedicated token for the smoke runner |
| Parity | Staging runs the **built** CSS/JS (`make css` + Astro build), not dev servers |

**Gates (all must pass before promotion)**

| ID | Gate | Command / check | Pass criterion |
|---|---|---|---|
| PUB-01 | Backend suite | `manage.py test` (all apps, not just `apps.pages`) | exit 0 |
| PUB-02 | Admin suite | `manage.py test apps.*.tests_admin` | exit 0, ADM-01…ADM-06 green |
| PUB-03 | Contract | `manage.py fragment_contract --check` | exit 0 |
| PUB-04 | Frontend | `bun run check` + `bun test` | exit 0 |
| PUB-05 | Build | `make build` | exit 0, `dist/` produced |
| PUB-06 | Staging e2e | `E2E_BASE_URL=https://staging… bunx playwright test --grep @staging` | read-only specs + one write path green |
| PUB-07 | Selenium deploy smoke | `npm run test:e2e` with `--headless` and the staging origin | exit 0, no console errors |
| PUB-08 | Visual evidence | screenshots at 360/768/1440 for home, webinar detail, profile | refreshed, attached to the publish record |
| PUB-09 | Admin reachability | `/admin/`, `/django-admin/` on staging | 200 for superuser, redirect for anonymous |
| PUB-10 | Publish checklist | `PUBLISH-checklist.md` items ticked | zero open boxes |

**Promotion**

1. Staging green on every gate; record the run URL and commit in the publish record.
2. Tag the build; deploy the same artifact to production (no rebuild).
3. Post-deploy smoke: `PUB-06` read-only subset against production + `PUB-09`.
4. If any gate fails, promotion stops — staging is redeployed, never patched in place.

The `@staging` tag marks specs that are read-only or clean up after themselves; write specs
stay on the local/CI database (§4.4) so a staging run cannot corrupt seeded content.

### 3.8 App delivery and activation (platform + POS desktop)

The delivery contract is [`apps-packages-cloud-delivery.md`](apps-packages-cloud-delivery.md).
It is tested in three places because it spans a server, a browser page and a Rust gate —
none of the three can prove the other two.

| ID | What | Where | Assertion |
|---|---|---|---|
| DLV-T1 | Registry models and APIs | `backend/apps/apps_registry/tests*.py` | release immutability, unique `(release, os, arch, kind)`, yank hides from `GET /apis/apps/releases/` |
| DLV-T2 | Enrolment chain (ENR-01…ENR-06) | same app | single-use code, 10 min TTL, device-limit 409, token family rotation, unlink revokes |
| DLV-T3 | Snapshot issuer | same app | Ed25519 verifies with the public key; `exp`/`grace_until` bounds; `jti` recorded; no plan row read at issue time |
| DLV-T4 | Gate logic | `POS/main` `cargo test --lib licensing` | the six `Gate` states from snapshot + clock; >48 h clock rollback forces heartbeat; tampered snapshot rejected |
| DLV-T5 | Download page | `e2e/download.spec.ts` (platform) | owning tenant sees its package rows only; stranger gets 403; unsupported platform has no button; checksum shown |
| DLV-T6 | Signed URL | backend + e2e | 5 min TTL, tenant-scoped, reuse by another tenant rejected |
| DLV-T7 | KIOSK activation rule | backend | no active `pos`/`pos_crm` → 409 with the limit named; snapshot has no `pos.checkout` |
| DLV-T8 | Install smoke | clean Windows VM (manual gate DLV-R3) | launch → enrol → sell → offline 14 days → still sells; day 15 read-only |
| DLV-T9 | Copied installation | VM | folder copy to a second machine lands `locked`, original keeps working |
| DLV-T10 | Secret leak | CI grep over `dist/`, installer payload and downloaded page | no signing key, refresh token or provider key in any artefact |

Rule from §2 applies: a behaviour provable with `Client` + ORM gets no browser test, and
DLV-T8/DLV-T9 are deliberately not automated — they are release gates, not unit tests.

## 4. Playwright plan

### 4.1 Shared fixtures (`frontend/e2e/fixtures/`)

```ts
// auth.ts — one login, three roles, no per-test password typing
import { test as base, expect, type Page } from '@playwright/test';

type Role = 'user' | 'moderator' | 'staff' | 'admin';

export const test = base.extend<{ as: (role: Role) => Promise<Page> }>({
  as: async ({ browser }, use) => {
    const contexts = new Map<Role, Awaited<ReturnType<typeof browser.newContext>>>();
    await use(async (role) => {
      if (!contexts.has(role)) {
        const ctx = await browser.newContext({
          storageState: `e2e/.auth/${role}.json`,
          baseURL: process.env.E2E_FRONTEND_URL ?? 'http://127.0.0.1:3000',
        });
        contexts.set(role, ctx);
      }
      return contexts.get(role)!.newPage();
    });
    for (const ctx of contexts.values()) await ctx.close();
  },
});

export { expect };
```

`globalSetup` writes one `storageState` per role **once**, using the seeded accounts. This
removes login from every spec and makes the role matrix cheap.

### 4.2 Role × surface matrix

| Surface | anonymous | user | moderator | staff | tenant admin | superuser |
|---|---|---|---|---|---|---|
| `/profile/` tabs | login CTA | own data | own data | own data | own data | own data |
| `/profile/subscription/` | login CTA | own plan | own plan | own plan | own plan | own plan |
| `/admin-app/` | redirect | 403 | 403 | dashboard | tenant rows only | all rows |
| `/admin-app/subscriptions/` | redirect | 403 | 403 | read | read + edit own tenant | full |
| `/admin/` (Wagtail) | redirect | login | 403 | 200 | 200 | 200 |
| `/webinars/` (public) | 200 | 200 | 200 | 200 | 200 | 200 |

Every cell is an assertion in `admin-access.spec.ts` — one `test.describe` per surface,
one `test` per role.

### 4.3 New specs

| Spec | Covers | Key assertions |
|---|---|---|
| `admin-access.spec.ts` | §4.2 matrix | status codes, no data leak in body, `Cache-Control: no-store` |
| `admin-subscriptions.spec.ts` | list → filter → open → change plan → save | row count changes, toast, audit row appears |
| `admin-workflows.spec.ts` | create workflow, run, see run log | step states, dead-letter row visible |
| `admin-canvas.spec.ts` | drag node, connect edge, save, reload | graph identical after reload; invalid edge rejected |
| `profile-tabs.spec.ts` | five tabs, deep links, signed-out | tab persists on refresh, back button works |
| `profile-billing.spec.ts` | plan display, invoice list, cancel flow | state label changes, confirm dialog keyboard-only |
| `i18n-rtl.spec.ts` | `?lang=ar` on public + admin | `dir="rtl"`, mirrored nav, no horizontal overflow at 360 px |
| `a11y-smoke.spec.ts` | admin + profile | focus order, one `h1`, visible focus ring, contrast via computed style |

### 4.4 Selector and stability rules

- Prefer role/label selectors. Where the DOM is generated, add `data-testid` — never
  target Tailwind classes.
- No `waitForTimeout`; use `expect(locator).toBeVisible()` / `waitForResponse`.
- Each spec seeds only what it owns and cleans up in `afterEach` via the API.
- Keep `workers: 1` for specs that write; allow parallel read-only specs by project tag
  (`@readonly`) once the DB is split (see §7 fix 2).

### 4.5 Platform parity

Port the fixtures + `admin-access.spec.ts` to `platform/frontend/e2e/` in the same shape,
then add the platform-only specs above. The two suites must not share a config file; they
share **conventions** and the util package described in §6.

---

## 5. Selenium plan

Selenium stays, narrowly:

| Keep | Why |
|---|---|
| `tests/learning-e2e.py` | Runs against a *deployed* origin, not the dev stack; catches proxy/asset/console failures Playwright's dev run cannot |
| One login path | Proves the real cookie/redirect chain on the deployed domain |

Do not grow it:

- No new Selenium specs. New behaviour goes to Playwright.
- Move the shared assertions (course loads, video link safe, no console errors) into the
  Playwright `learning.spec.ts` so the two do not drift.
- Add `--headless` and an explicit `E2E_BASE_URL` check; fail fast with a clear message
  when the origin is unreachable (today it times out generically).

Boundary table:

| Question | Playwright | Selenium |
|---|---|---|
| Does the admin guard work? | ✅ | — |
| Does the deployed origin serve CSS/JS? | — | ✅ |
| Does HTMX swap content? | ✅ | — |
| Does login work through the real proxy? | ✅ (dev) | ✅ (deploy) |
| Visual/RTL at 360 px? | ✅ | — |

---

## 6. Utils to add

### Frontend (`frontend/tests/utils/` — plain TS, importable by both suites)

| Module | Exports | Purpose |
|---|---|---|
| `auth.ts` | `loginAs(page, role)`, `storageStateFor(role)`, `logout(page)` | one login implementation |
| `seed.ts` | `ensureUser(role)`, `ensureTenant(name)`, `ensurePlan(code)`, `resetFixture(key)` | API-driven setup/teardown |
| `selectors.ts` | `byTestId`, `rowByText`, `tabByName` | selector vocabulary |
| `network.ts` | `expectNoConsoleErrors(page)`, `waitForApi(page, path)` | console/API assertions |
| `a11y.ts` | `assertOneH1`, `assertFocusVisible`, `assertNoHorizontalOverflow` | cheap accessibility gates |
| `rtl.ts` | `assertRtl(page)`, `assertMirrored(nav)` | Arabic checks |
| `money.ts` | `parseMoney(text)`, `expectMoney(locator, amount, currency)` | billing assertions without float drift |

### Backend (`backend/core/testing/`)

| Module | Exports | Purpose |
|---|---|---|
| `factories.py` | `make_user`, `make_tenant`, `make_plan`, `make_subscription`, `make_device` | deterministic fixtures, no fixtures JSON |
| `admin_case.py` | `AdminTestCase` (staff client, `assert_forbidden`, `assert_changelist`, `all_admin_urls()`) | the §3 catalogue in one base class |
| `asserts.py` | `assert_num_queries_at_most`, `assert_no_secret_in`, `assert_event_written` | domain assertions |
| `graph.py` | `assert_valid_graph`, `assert_rejected` | workflow/canvas validation helpers |

Rules: utils contain **no product logic**; if a helper needs a rule, the rule belongs in
the app and the helper calls it.

---

## 7. Fixes found in this analysis

1. **`reverse()`-only admin assertions.** `AdminPanelSmokeTests` breaks on a Wagtail
   rename. Widen it to assert both the URL name and the literal path.
2. **One SQLite DB, serialized suite.** The config comment already names the cause. Before
   the admin suite grows, split read-only specs into a `@readonly` project that may run in
   parallel, and give write specs their own fixtures. Without this, the suite's wall time
   scales linearly with every new admin spec.
3. **Overlapping learning assertions** in Selenium and Playwright. Pick Playwright as the
   owner; keep Selenium to deployment smoke only.
4. **No `data-testid` convention**, so specs reach for classes. Add the convention in
   `selectors.ts` and apply it as components are touched — not as a repo-wide sweep.
5. **Platform has specs but no admin product**, so its suite cannot cover §4.2 until the
   admin panel lands. Land `admin-access.spec.ts` with the panel's P2 phase, not before;
   a spec for a route that 404s is noise.
6. **Playwright version skew** (`platform ^1.62.0`, `custom-platform 1.49.1` + symlink).
   Pin both before adding the shared fixture package, or the same fixture runs on two
   different runners.
7. **`apps/pages/tests.py` is ~2 900 lines.** New admin/domain tests go in
   `tests_admin.py` / `tests_subscriptions.py`; do not append to the monolith.

---

## 8. CI wiring

```yaml
# .github/workflows/… (extend the existing structa-render-road.yml pattern)
backend-admin:
  run: |
    cd Clients/custom-platform/backend
    python manage.py check
    python manage.py test apps.pages.tests_admin apps.events.tests_admin \
      apps.tasks.tests_admin -v 2
backend-full:
  run: |
    cd Clients/custom-platform/backend
    python manage.py test -v 1          # PUB-01 — the whole suite, not one app
e2e-admin:
  run: |
    cd Clients/custom-platform/frontend
    npx playwright test e2e/admin-*.spec.ts e2e/profile-*.spec.ts --project=chromium
e2e-features:
  run: |
    cd Clients/custom-platform/frontend
    npx playwright test --grep "@feature" --project=chromium
flyonui-boundary:
  run: |
    ! grep -q flyonui Clients/custom-platform/frontend/package.json
    ! grep -rqE 'btn-|card-body|modal-box' Clients/custom-platform/frontend/dist --include='*.html'
staging:
  needs: [backend-full, backend-admin, e2e-features]
  run: |
    scripts/deploy-staging.sh && scripts/publish-gates.sh   # PUB-03…PUB-10
```

Gates:

- A new admin URL must appear in `all_admin_urls()`; a test enumerates the registry and
  fails when a registered model has no access test.
- `assert_no_secret_in` runs on every response body in the admin specs.
- Coverage floor for `apps/subscriptions/` (platform): 85 % statements on the state
  machine and entitlement modules only — not a repo-wide number.

---

## 9. Acceptance criteria

| # | Criterion |
|---|---|
| 1 | Every route in §4.2 has an assertion for all six roles |
| 2 | Every model in `admin.site._registry` is reached by ADM-04 |
| 3 | Subscription state machine has one test per legal transition and one per illegal transition |
| 4 | Cross-tenant reads return 404 (not 403) and are tested for at least two models |
| 5 | Canvas graph round-trip and validation are tested at unit level and in one browser spec |
| 6 | Selenium runs only the deployment smoke and still passes |
| 7 | New specs use the shared fixtures; no spec contains an inline login |
| 8 | Suite wall time stays under 8 minutes serial |
| 9 | Every `WEB-*` and `PLT-*` feature in §3.6 has its suite landed before that feature is called done |
| 10 | custom-platform promotes only through §3.7: every `PUB-*` gate green on the same commit |
| 11 | Staging is `noindex` + auth-gated, runs built assets, and never shares a database with production |
| 12 | `flyonui` appears in exactly one manifest (`platform/frontend/package.json`) and in no public bundle (PLT-10) |
| 13 | Admin access tests exist for both projects; platform's admin specs land with its P2 phase, not before |

---

## 10. Skills

| Skill | Use |
|---|---|
| `.agents/skills/playwright-best-practices` | Fixtures, storage state, flake control, selectors |
| `.agents/skills/django-perf-review` | Query-count assertions in admin lists |
| `.agents/skills/operit-backend` | Project-specific backend conventions |
| `.agents/skills/operit-doc-authoring` | Recording test evidence in the plan set |
| `.agents/skills/component-structure-check` | Keeping `tests/utils` out of component imports |
| `bunx skills find` → `currents-dev/playwright-best-practices-skill` (~110K installs) | Keep the vendored Playwright skill current |

Skills to create once the suite lands:

| Skill | Contents |
|---|---|
| `admin-permission-matrix` | Generates the §4.2 matrix spec from the role table |
| `django-admin-testcase` | Scaffolds `tests_admin.py` entries for a model (filters, search, actions, inlines) |
| `playwright-auth-fixtures` | Emits the fixture + `globalSetup` pair for a new product |
