# Structa Cloud — Webinars, Accounts, Roles & Language Parity

> **Status:** In progress — M0 (language fixes) and M5 (catalogue language parity,
> §6), the W1 IA/routing half and W1 seed volume (3 published webinars, §8) all
> landed; W2–W4, W6.2 translations, the `x-show` panels and the blog/webinar
> listing merge remain open (§7, §8.2)
> **Owner:** custom-platform product team
> **Scope owner:** the custom-platform product (`Clients/custom-platform/`)
> **Runtime identity:** `structa-main` (unchanged)
> **Branch:** `generic` · **Date:** 2026-11-17 · **Updated:** 2026-11-23
> **Tags:** `#custom-platform` `#webinars` `#i18n` `#allauth` `#roles` `#fusion` `#smtp`

This document is the analysis + execution plan for one request bundle:

1. `/courses/` renders with no meaningful content.
2. Rename **courses → webinars** across the whole site, with corrected content and a coherent user journey.
3. Complete the login process end to end.
4. Remove `custom-platform@gmail.com` from SMTP/identity; author address is `operit.softwares@gmail.com`.
5. Decide which installed **skills** apply to this work.
6. Enhance **profile cards** and add **moderation / private** tabs using django-fusion.
7. Add a **roles** layer to the backend.
8. Fix the **language button** and verify content/design parity between the Astro (`:3000`) and Django (`:8074`) roads, including language switching.

---

## 0. Prompt decomposition

| # | Intents in the request | Interpretation used here |
|---|---|---|
| 1 | "check `/courses/` has no content", "enhance the page" | Diagnose *why* the page looks empty, then fix structure + copy + states (not just add filler). |
| 2 | "rename courses to webinars … correct the content and user journey for full website" | IA rename across routes, nav, models, API, copy, SEO, redirects + an explicit enrollment journey. |
| 3 | "check login with complete process" | Audit the allauth flow (signup → verify → login → profile → logout, reset, MFA, social) and close gaps. |
| 4 | "remove custom-platform from smtp email … email of the author operit.softwares@gmail.com" | Change every default sender/identity to the new address; flag the credential + DNS steps. |
| 5 | "check the skills could be use to finish related tasks" | Map installed skills to workstreams. |
| 6 | "enhancements for profile cards and tabs for moderations and private usage from django fusion" | Reuse fusion components for public profile cards, a private account tab and a moderation tab. |
| 7 | "from project added backend for roles" | Add/integrate a role model + enforcement (currently a dormant model). |
| 8 | "fix language button … same content and designs on both domains … check project changing language" | Root-cause the switcher, fix both roads, and verify parity. |

---

## 1. Findings (measured, not assumed)

Verification was run against the live dev stack (`astro dev` on `:3000`, Django on `:8074`, DB `Clients/custom-platform/db.sqlite3`).

### 1.1 The courses page is not "empty" — it is a one-item catalog with event copy

```
GET :3000/courses/            → 200, <main> text = 18 lines
GET :8074/courses/            → 200, <main> text = 18 identical lines
GET :8074/api/courses/        → pagination.total = 1
DB learning_course            → 1 row (ship-django-products, en, intermediate)
```

The rendered body is:

| Section | Actual copy | Problem |
|---|---|---|
| Hero | "workshops · between the events" / "Practical sessions between the big days" | Workshop/event language on a course catalog |
| Catalog | "Research, from protocol to publication" / "Each course combines methodological clarity… next study, review, dataset, or manuscript" | Medical-research copy inherited from another product |
| Grid | one card ("Ship Django Products with HTMX and Alpine") | No meaningful catalog |
| CTA | "Bring a workshop to your team" | Third, unrelated message |

So there are three defects: **one** published course, **mismatched** hero/CTA content, and a **copy collision** between courses, workshops and events.

### 1.2 Content and design parity today: identical in English

The Astro page and the Django page return the same 18 content lines, in the same order, from the same backend fragment and the same compiled `fusion.css`. Parity is structural (`apps/handlers/fragments.py` is the single content source; `globals.css` compiles the shared tokens for both roads). **Parity holds in English and breaks in every other language** (see 1.3).

### 1.3 Language switching: three independent defects

| Defect | Evidence | Effect |
|---|---|---|
| `/i18n/setlang/` is **not proxied** by the Astro dev server | `POST :3000/i18n/setlang/` → **404** (proxy list had `/accounts`, `/apis`, `/fragment`, `/api`, `/admin`, … but not `/i18n`) | Switcher POST fails → `catch` restores the previous language → **the button appears dead on :3000** |
| The switcher used a **relative** URL | `fetch('/i18n/setlang/')` | Would also fail in a static Astro build, where the frontend host serves HTML itself |
| django-fusion middleware **overwrote the response cookie** with the pre-view language | `POST /i18n/setlang/ {'language':'ar'}` returned `Set-Cookie: django_language=en` | Cookie and session disagreed; a stale `en` cookie survived |
| The Django-road switcher **never called** `setlang` | `header.html` only wrote `localStorage` + a client-side cookie | Server session never updated (`resolve_language` prefers session over cookie) and the page never reloaded, so nothing visibly changed |
| **`x-show` effects never fire in the header components** | After a real click `open === true` (and `:aria-expanded` updates) but the panel keeps `style="display:none"` and `_x_isShown === false`; `setVisibility` never re-runs | The dropdown **never opened** — the switcher had nothing to click. Same pattern affects the nav dropdowns and the mobile ✓ markers (all still `x-show`) |

Translation content itself is also missing:

```
DB content_pagetranslation   → 0 rows
GET /apis/content/languages/ → coverage  {en:0, ar:0, sv:0, fr:0, de:0, es:0, pt:0}
GET /apis/pages/courses/?lang=ar → identical English hero
DB learning_coursetranslation → 6 rows (course record only, no page content)
```

**Conclusion:** the switcher can now persist and flip `<html lang dir>` on both roads, but *translated page copy does not exist yet*, so page bodies stay English until W6.2 authors translations.

### 1.4 Login

- Allauth is configured with email-only login and mandatory verification (`ACCOUNT_LOGIN_METHODS={"email"}`, `ACCOUNT_SIGNUP_FIELDS` email+password, confirmation required before login).
- `/accounts/*`, `/profile/*` and `/api/auth/*` are proxied on :3000 so both roads share one branded auth surface.
- Header auth state comes from `/apis/auth/status/`; logout uses the headless session DELETE with a CSRF fallback to `/accounts/logout/`.
- Still open (carried from the 2026-11-17 session log): headless **MFA challenge**, social provider availability/onboarding, and editor preview context.

### 1.5 Email identity

`custom-platform@gmail.com` appeared in **10 source files** (config cascade, compose defaults, settings, newsletter fallbacks, contact API/seed copy, Astro contact block, generated site-config). All have been changed in this session — see §5.

### 1.6 Roles

- `UserRole` exists at `backend/apps/domain/services/email/models.py:1163` (roles: supervisor, manager, instructor, content_manager; hierarchy 4→1; `db_table = ca_user_role`). It is **not enforced anywhere** and has **0 rows**. It also lives in an email service module, which is the wrong home.
- `core/management/commands/seed_plugin_roles.py` seeds plugin permissions (`course.view`, `course.manage`, …) through Django groups (`auth_group` = 7 rows).
- django-fusion ships role constants/enums (`ROLE_MODERATOR` in `config/constants.py`, `Role.MODERATOR` in `enums.py`, plus `comp/tags/user_role` helpers).

So there are **three parallel role concepts** (UserRole, auth groups, fusion enums) with no single enforcement layer.

### 1.7 Profile & moderation surfaces

`backend/apps/pages/templates/pages/partials/profile_panel.html` already renders HTMX tabs:
`overview`, `learning`, `orders`, `blog`, `moderation` (permission-gated), `security`, plus form tabs `details`, `photo`, `privacy`.
`backend/plugins/blog/templates/blog/moderation_queue.html` provides the moderation list. What is missing is a **public profile card**, consistent tab chrome from django-fusion, counts/badges, and a private-visibility contract.

### 1.8 Skills available in this workspace

| Skill | Use here |
|---|---|
| `operit-backend` | Django/Wagtail/fusion conventions, migrations, handler contracts (W1, W4, W5) |
| `operit-docs`, `operit-doc-authoring`, `documentation`, `writing-documentation-with-diataxis` | This plan and the W1–W6 runbooks |
| `design-taste-frontend`, `design-system-tokens`, `redesign-existing-projects` | Catalog/card/enhancement design (W1, W6.4) |
| `perf-astro`, `playwright-best-practices` | Astro road + E2E verification (W6, W8) |
| `content-creator`, `content-production` | Webinar copy, SEO, journey copy (W1.3) |
| `django-perf-review` | Query counts for catalog/role lookups (W1, W4) |
| `nx-workspace`, `context7` | Workspace targets and library API lookups |
| `human-review` | Pre-merge review gate |

Workspace-level (optional): `agent-reach`, `animate`, `graphify`, `ponytail`, `freellmapi-proxy`, `freeloader` from `.agents/skills/`.

---

## 2. Workstreams

### W1 — Courses → Webinars (IA, content, journey)

**1.1 Decide the URL contract (decision needed).**

| Option | Shape | Trade-off |
|---|---|---|
| **A (recommended)** | `/webinars/` canonical, `/courses/` → 301, API stays `/api/courses/` | Clean public URL, no data migration, API churn avoided |
| B | Rename model/API too (`/api/webinars/`) | Larger diff, breaks clients and the Astro `fetchCourseList` contract |

**1.2 Rename surfaces (with A):**
- Wagtail page: title/slug/hero/CTA for `courses` → `webinars` (seed `seed_pages.py`, live page edit), nav label, fragment-contract entry (`apps/handlers/fragments.py`), sitemap/robots, `hx_nav` route map.
- Astro: `src/pages/courses/*` → `src/pages/webinars/*` (or keep `/webinars/` rendering the same component), header/footer links, `src/lib/api.ts` type names (`CourseCard` may stay internal).
- Tests: fragment contract, header-page crawl, Astro build routes, e2e selectors.
- Redirect map: `/courses/`, `/courses/<slug>/`, `/learning/` → `/webinars/…`.

**1.3 Content correction (the actual "no content" fix):**

| Section | New intent |
|---|---|
| Hero | "Webinars" — live + on-demand sessions on shipping software; audience + cadence |
| Catalog | Only webinar rows: title, host, level, duration, date/replay, language, price/free |
| Empty state | Explicit "next cohort opens <date>" CTA, not a generic "temporarily unavailable" |
| Card | Status chip (live / upcoming / replay), host, duration, seats, CTA "Reserve a seat" |
| Detail | Agenda, host bio card, prerequisites, what you will build, replay access rules |
| CTA | "Bring a webinar to your team" replaces the workshop CTA |

**1.4 User journey (acceptance):** `/` → `/webinars/` → `/webinars/<slug>/` → auth-gated enroll → cart/checkout or free enroll → confirmation email → `/profile/?tab=learning` shows the webinar + join link → replay/recording + certificate when applicable. Every step must survive a logged-out start (login returns to the same webinar).

**1.5 Acceptance criteria**
- `/courses/` 301s to `/webinars/`; sitemap lists only `/webinars/`.
- Catalog renders ≥ 3 published webinars (seed), never a lone card.
- Hero/CTA/catalog copy contains no "research/manuscript/workshop" leftovers; `rg -i "manuscript|protocol to publication" backend/apps/pages` is clean.
- `make check`, `make contract-check`, `bun run build` green; e2e covers catalog → detail → enroll.

### W2 — Login and account completion

1. Walk the full flow on both origins: signup → confirmation email → confirm link → login → `/profile/` → tab switch → logout.
2. Verify CSRF/session behavior across the dev proxy (`/accounts`, `/api/auth`, `/profile`).
3. Close the two known gaps: headless MFA challenge in the login modal, and social provider availability + onboarding copy.
4. Account data isolation: two accounts must never see each other's orders/enrollments/registrations (`/apis/events/registrations/`, cart merge).
5. Password reset + email change confirmation (email changes must never self-verify).

**Acceptance:** a scripted flow (backend tests + one Playwright spec) that starts signed out on `:3000`, ends signed in at `/profile/` with the right tab visible, and proves a second account cannot read the first's data.

### W3 — Email identity

**Done in this session (M0):** every source default/identity now uses `operit.softwares@gmail.com` (10 files, §5).

**Remaining:**
1. Set `EMAIL_HOST_USER=operit.softwares@gmail.com` + a Google **app password** in `EMAIL_HOST_PASSWORD` (`.env` only — never committed), and `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`.
2. Re-seed / edit the Contact page so the live DB rows match the new address (seed copy changed, DB content unchanged).
3. Regenerate `frontend/src/config/site-config.json` with `make config-front` after config edits.
4. Add SPF/DKIM alignment if outbound mail is ever sent *as* the domain rather than via Gmail.

**Acceptance:** `POST /apis/contact/` and a newsletter subscribe both log "from: operit.softwares@gmail.com" (console backend) or arrive with that From header (SMTP).

### W4 — Roles backend

1. **Consolidate**: move `UserRole` out of `apps/domain/services/email/models.py` into a proper `apps/domain/models/users/roles.py` (state-only migration, `db_table='ca_user_role'` preserved), or deprecate it in favour of Django groups seeded by `seed_plugin_roles`. Decision required — one concept must win.
2. **Single enforcement layer**: expose `user_has_role(user, role)`, `highest_role(user)` and decorators/mixins that wrap django-fusion's `comp/tags/user_role` helpers; do not create a fourth checker.
3. **Apply it**: moderation tab + queue (`blog` approve/reject), catalog management (`course.manage`), profile module links, API guards returning 403 (not 302) for JSON clients.
4. **Admin**: register the role assignment with `assigned_by`, and a management command to grant/revoke (`grant_role <email> <role>`).
5. **Seeding**: extend `seed_plugin_roles` to map roles → group permissions idempotently.

**Acceptance:** assigning `instructor`/`manager` changes visible tabs and API access; a non-moderator gets 403 on moderation endpoints; `ca_user_role` is populated and asserted by tests.

### W5 — Profile cards, moderation & private tabs (django-fusion)

1. **Public profile card** (`{% comp %}` or a shared partial imported by both roads): avatar, display name, role badge, bio, links, "member since". Rendered on webinar detail (host) and on `/profile/`.
2. **Tab chrome from fusion**: adopt the shared tab/table/pagination/notification components instead of per-page markup; keep HTMX `hx-get` → `/profile/settings/<tab>/` contract and `aria` roles.
3. **Moderation tab**: queue with counts, approve/reject HTMX actions, empty state, permission gate (W4).
4. **Private tab**: privacy/visibility controls (profile visibility, email display, marketing opt-in) writing through the existing form tabs (`details`, `photo`, `privacy`), with `Cache-Control: private, no-store`.
5. **Deduplicate the language switcher**: django-fusion already ships `templates/components/language_switcher.html`; both roads should render one implementation instead of three inline copies.

**Acceptance:** tabs are keyboard-operable, forbidden tabs are absent (not just disabled), private responses are `private, no-store`, and the same card partial renders identically on both roads.

### W6 — Language button and road parity

**6.1 Landed in this session (M0):**

| File | Change |
|---|---|
| `frontend/astro.config.mjs` | Added `/i18n` dev proxy → `BACKEND_URL` |
| `frontend/src/components/ui/LanguageSwitcher.astro` | Posts to `browserEndpoint('/i18n/setlang/')`; dropdown now toggles a `hidden` class (`x-bind:class`) instead of `x-show`/`x-cloak`, so the panel actually opens |
| `backend/apps/pages/templates/pages/partials/header.html` | Both switchers POST `setlang` (CSRF enforced) then reload; `init()` no longer re-persists on every page load; panels use `x-bind:class` instead of `x-show` |
| `libs/django-fusion/.../middlewares/language.py` | Response cookie now reflects a language persisted by the view (session re-read after `get_response`) |

**Verified (fresh Django process, test client):**

```
POST /i18n/setlang/ {'language':'ar'} → 200, cookie=ar, session=ar
GET  /courses/                        → <html lang="ar" dir="rtl">, Content-Language: ar
GET  /courses/?lang=sv                → <html lang="sv">
GET  /courses/ (cookie django_language=pt) → <html lang="pt">
```

**Verified in the browser — Astro road (`:3000/courses/`):** dropdown opens (`display: block`), choosing العربية produces `lang=ar`, `dir=rtl`, `localStorage.fusion-lang=ar`, `cookie django_language=ar`, button label `🇸🇦 AR`.

**Verified in the browser — Django road (`:8074/courses/`):** dropdown opens in both placements, choosing Français reloads and yields `<html lang="fr">` + `cookie django_language=fr`.

**Parity:** `<main>` text of `:8074/courses/` and `:3000/courses/` is byte-identical (18 lines each); both roads share the same compiled tokens and font stack.

`bun run check` → 0 errors. `make -C backend check` → 0 issues, contract OK (19 fragments), header crawl OK (24 URLs, all 200).

> The Python middleware change needs a **backend restart** to take effect on the already-running `:8074` process; the Astro server picked up the config change on its own.

**6.2 Remaining work**

1. **Author translations** (blocking real language switching): `content_pagetranslation` is empty and coverage is 0 for all languages. Seed ar/sv/fr/de/es/pt overlays for the webinar pages, nav labels and CTA copy.
2. **Astro request-scoped language**: pages currently fetch content with `CONTENT_LANGUAGE` (build constant), so `/courses/?lang=ar` on `:3000` is always English. Add `resolveRequestLanguage(Astro)` (cookie → query → default) and thread it into `cachedPageData`, `cachedNavigation`, and the course fetch (cache key must include the language).
3. **Single switcher component** (see W5.5) so the three copies cannot drift.
4. **RTL/design parity audit**: run `ar` at 390px and 1440px on both roads, check logical properties (`ms-/me-/start-/end-`), icon mirroring, and that the compiled Django CSS matches the Astro build after `make css`.
5. **Parity check in CI**: fetch `<main>` text from `:8074/<path>/` and `:3000/<path>/` for the header page list and diff them; fail on drift.
6. **Audit the remaining `x-show` panels** (~17 components: nav dropdowns, user menu, mobile menu, login modal, FAQ, search, cart badge). The header's `x-show` effects are dead even though state and `x-bind` update, which is why the language panels were switched to `x-bind:class`. Until that Alpine issue is fixed at the root, those panels rely on the same broken directive — reproduce with the probe in §1.3 and fix the entrypoint/integration, not each panel.

**Acceptance:** choosing Arabic on either origin changes `<html lang/dir>`, the nav/UI strings, and (once 6.2.1/6.2.2 land) the page copy; the preference survives navigation between Astro and Django routes; parity diff is empty for every header URL.

### W7 — Skills program → see §1.8 mapping; adopt `operit-backend` + `design-taste-frontend` + `playwright-best-practices` as the standing trio for this product.

### W8 — Verification harness

```bash
cd Clients/custom-platform
make check                 # config + astro check + backend check (contract)
make contract-check        # fragment contract drift gate
make backend-test          # apps.pages + learning + blog tests
cd frontend && bun test    # frontend unit tests
make e2e                   # Playwright (both servers required)
```

Language checks (kept as the regression recipe for W6):

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST :3000/i18n/setlang/ --data language=ar   # proxy reachable
curl -s -D - -o /dev/null :8074/courses/ -H "Cookie: django_language=ar" | grep -i content-language
```

---

## 3. Sequence

| Milestone | Contents | Depends on |
|---|---|---|
| **M0 (done)** | Language button root cause fixed on both roads; SMTP/identity address changed; evidence captured; this document | — |
| **M1** | W1 URL decision + seed content; `/webinars/` route + redirects; catalog copy | URL decision (A/B) |
| **M2** | W4 roles consolidation + moderation gate; W5 profile card + tabs | M1 copy (tabs reference webinars) |
| **M3** | W6.2 translation authoring + Astro request language + parity check | M1 pages final |
| **M4** | W2 login completion (MFA/social), W3 SMTP credentials + reseed | M0 email change |

## 4. Risks and decisions

| Risk / decision | Note |
|---|---|
| **URL rename strategy (A vs B)** | Recommend A (public `/webinars/`, keep `/api/courses/`) to avoid a data/client migration. Needs sign-off before M1. |
| Role model duplication | Three concepts coexist; consolidating touches migrations. Decide `UserRole` vs groups before W4 code. |
| Translation effort | 6 languages × ~8 pages is editor work, not code; without it the switcher only changes chrome/direction. |
| Sender change | New Gmail account needs an app password; until then SMTP sending fails while the console backend keeps dev working. |
| Shared library edit | The middleware fix lives in `libs/django-fusion` and affects other products positively (cookie now matches the view), but requires their test suites on the next run. |
| Running dev server | The Python middleware change needs a Django restart to take effect on `:8074`; the Astro config change already reloaded. |

## 5. Change log — this session

| File | Change |
|---|---|
| `frontend/astro.config.mjs` | `/i18n` dev proxy |
| `frontend/src/components/ui/LanguageSwitcher.astro` | absolute backend endpoint for `setlang` |
| `backend/apps/pages/templates/pages/partials/header.html` | desktop + mobile switchers persist via `setlang` then reload; no persist on init |
| `libs/django-fusion/src/django_fusion/core/middlewares/language.py` | honour a language persisted during the request |
| `backend/settings.py`, `Env/_site.yml`, `configs/site.yml`, `.env.example`, `docker-compose.yml` | sender/identity → `operit.softwares@gmail.com` |
| `backend/apps/pages/api.py`, `seed_pages.py`, `apps/content/services/newsletter.py` | contact/sender fallbacks → new address |
| `frontend/src/components/blocks/ContactForm.astro`, `frontend/src/config/site-config.json` | contact identity → new address |

---

## 6. M5 — Catalogue language parity (2026-11-18)

### Problem

Every product listing showed each product once per language: the `Product`
snippet catalogue held 5 English rows plus 4 Arabic rows whose `detail_slug`
pointed at the English product page, and `/shop/`, `ShopPage.get_shop_items()`
and `/apis/products/` rendered all of them. `/apis/products/` also returned
every language unless `?language=` was passed.

### Change

| File | Change |
|---|---|
| `backend/apps/content/models/products.py` | `Product.catalog(language, rows=None)` groups rows by `detail_slug or slug`, prefers the requested language, falls back to English, then any row |
| `backend/apps/pages/models.py` | `ShopPage.get_shop_items(language=None)` localises through `Product.catalog()` and defaults to `get_language()` |
| `backend/apps/pages/api.py` | `/apis/products/` defaults `language` to `_requested_content_language(request)` and returns the collapsed catalogue |
| `backend/apps/pages/tests.py` | `ProductCatalogueLanguageTestCase` (4 tests) |

### Verified

```
GET /apis/products/                     → 5 rows, lang en
GET /apis/products/?language=ar         → 5 rows, 4 ar + 1 en fallback
GET /apis/shop/                         → 5 items
GET /apis/shop/ (django_language=ar)    → 5 items, Arabic titles
GET /shop/ (django_language=ar)         → 5 cards, Arabic titles
```

`manage.py check` clean, `makemigrations --check` no changes, 4/4 tests OK,
backend and Astro logs free of errors.

### Still open in this plan

- **W6.2.1 translations** — `content_pagetranslation` is still empty, so page
  copy stays English; the catalogue is now the only fully localised surface.
- **W6.2.2 Astro request-scoped language** — Astro still fetches content with
  the build-time `CONTENT_LANGUAGE`; the catalogue API is localised, page data
  is not.
- **W4 roles consolidation** (needs the `UserRole` vs groups decision).
- **W2 MFA challenge + social onboarding.**
- **Blog + webinar listing merge** — not started; needs an IA decision
  (combined feed vs shared listing component). Proposal: one
  `/webinars/#library` grid with a "From the blog" strip fed by the blog API,
  and a matching strip on `/blog/`, rather than deleting either listing page.
- **W8 CI parity gate** — `make parity` is now a tool (`scripts/parity_check.py`,
  shipped 2026-11-18). Closed 2026-11-23: the `text-parity` job in
  `.github/workflows/structa-render-road.yml` boots both roads on SQLite and runs
  it (§8).

---

## 7. Verification pass — 2026-11-23

**Method:** read this plan against the committed tree (`generic`, HEAD
`0911c9f2`) and the local `db.sqlite3`. Suites were not re-run in this pass;
the entries below record what exists, not a green test run.

### 7.1 W1 — delivered vs open

| Item | State | Evidence |
|---|---|---|
| URL contract (option A) | ✅ | `backend/urls.py`: `courses/` and `courses/<slug>/` → `pages_redirects.courses_redirect` (permanent), `learning/` → `/webinars/`, catalogue API stays `/apis/courses/` |
| `/webinars/` on both roads | ✅ | `frontend/src/pages/webinars/{index,[slug]}.astro`; Django page + `/apis` teaser (`apps/pages/api.py`) |
| Copy correction | ✅ | `apps/pages/tests.py` asserts the research copy is gone from the webinar page |
| Catalog ≥ 3 published webinars | ✅ | **Closed 2026-11-23** — `learning_course` holds **3** published rows; `seed_learning` seeds `wagtail-content-operations` and `progressive-enhancement-forms` idempotently (§8) |
| Journey (enroll → email → profile tab → replay) | 🟡 | Enrolment and the profile learning tab exist; replay/recording access is not asserted anywhere |

### 7.2 Other workstreams

| Workstream | State | Evidence |
|---|---|---|
| W2 login completion | ⛔ open | No MFA challenge or social-onboarding work in the tree since 2026-11-17 |
| W3 email identity | ✅ code, 🟡 credentials | Author address is the fallback in the newsletter service and `ContactForm.astro` (`d5dc4577`); the SMTP app password is still an `.env` step |
| W4 roles | ⛔ open | `UserRole` still lives in `apps/domain/services/email/models.py`; `ca_user_role` has **0** rows; no `user_has_role` / `grant_role` enforcement layer exists |
| W5 profile cards / tabs | 🟡 partial | Tabs and moderation queue exist; no public profile card component, no private-tab cache contract |
| W6.1 language button | ✅ | Both roads POST `setlang` and reload; switcher partials now shared (`header_cart.html`, `language_switcher.html` from `be846e91`) |
| W6.2.1 translations | ⛔ open | `content_pagetranslation` has **0** rows; coverage is 0 for every language |
| W6.2.2 Astro request-scoped language | ⛔ open | Astro still fetches page data with the build-time `CONTENT_LANGUAGE` |
| W6.2.5 parity check | ✅ tool, ⛔ CI | `scripts/parity_check.py` (290 lines) + `make parity` (`1a879a8f`); redirect-aware, exits non-zero on drift |
| W6.2.6 remaining `x-show` panels | ⛔ open | Only the language panels were converted; the ~17 other `x-show` surfaces are untouched |
| Listing merge (blog + webinars) | ⛔ not started | No shared listing component; the blog keeps its own page |

### 7.3 What this pass changes in the plan

- W1 is no longer "W1–W4 open": the IA, redirects and copy landed; **seed
  volume** is the remaining W1 item.
- The parity gate moved from "to build" to "built, manual".
- Nothing else moved; the three zero-row / one-row counts above are the honest
  gap between the plan and the product.

## 8. Completion pass — 2026-11-23

A second pass the same day, this time changing the tree rather than only
recording it.

### 8.1 Closed

| Item | Change | Verification |
|---|---|---|
| W1 catalogue volume (≥ 3 published) | `EXTRA_COURSES` in `backend/plugins/learning/management/commands/seed_learning.py`: two short, free, published webinars — `wagtail-content-operations` (2 modules, 6 lessons) and `progressive-enhancement-forms` (2 modules, 6 lessons) — created only when missing | `seed_learning` run twice: first run `Created webinar …` twice, second run `Found webinar …` twice with no new rows. `learning_course` = 3 published, `learning_module` = 8, `learning_lesson` = 24. `/apis/courses/` returns 3; `/webinars/` renders the new titles |
| W8 CI parity gate | Third job `text-parity` in `.github/workflows/structa-render-road.yml`: SQLite migrate + `seed_pages`/`seed_navigation`/`seed_learning`, Django on `:8074`, Astro dev on `:3000`, wait-for-both, then `scripts/parity_check.py --json`; server logs uploaded on failure | Workflow YAML reviewed; the job itself has not run in CI from this machine |

Editors keep ownership: the seed only creates missing rows, so a description or
lesson edited in Wagtail survives later runs (same contract as the flagship
course). The two new webinars are English-only; they do **not** close W6.2.1
(page-copy translations), which is about `content_pagetranslation`.

### 8.2 Still open

Unchanged from §7 apart from the two rows above:

- **W6.2.1 page translations** — `content_pagetranslation` still 0 rows.
- **W6.2.2 Astro request-scoped language** — still build-time
  `CONTENT_LANGUAGE`; the Astro config is `output: 'static'`, so this needs an
  output-mode decision first.
- **W4 roles** — still 0 `ca_user_role` rows, no enforcement layer.
- **W2 login** — MFA challenge and social onboarding untouched.
- **W5 profile card / private-tab cache** — still partial.
- **W6.2.6 remaining `x-show` panels** — untouched.
- **Listing merge (blog + webinars)** — still not started; needs the IA decision.
- **W1 journey** — replay/recording access is still not asserted anywhere.

These eight rows are mirrored in the product register:
[`README.md`](README.md) §13 (C1–C9).

```bash
# re-measure before the next pass
cd Clients/custom-platform
sqlite3 db.sqlite3 "select count(*) from learning_course;"        # want >= 3
sqlite3 db.sqlite3 "select count(*) from content_pagetranslation;" # want > 0
sqlite3 db.sqlite3 "select count(*) from ca_user_role;"            # want > 0
```


## Follow-ups completed 2026-11-23 (rebrand sweep hand-off)

**Completed via rebrand sweep:**
- /brand/ grid populated with Operit POS+CRM boards (operit-pos + operit-crm ProductPages)
- All 5 public defaults rewritten from Structa Cloud to Operit POS/CRM copy
- All checks pass: npm run build (37 pages), npm run check (0 errors), manage.py block_coverage (84/84), manage.py check (clean)

**Remaining open items from this plan (unchanged):**
- W2 login completion (MFA challenge, social onboarding)
- W3 email identity (SMTP app password .env step)
- W4 roles consolidation (UserRole vs Django groups, enforcement layer)
- W5 profile cards / private-tab cache contract
- W6.2.1 page translations (content_pagetranslation: 0 rows)
- W6.2.2 Astro request-scoped language (build-time CONTENT_LANGUAGE)
- W6.2.6 remaining x-show panels (~17 surfaces)
- Listing merge (blog + webinars) IA decision needed
- W1 journey (replay/recording access not asserted)

These eight rows are mirrored in the product register: README.md §13 (C1–C9).
