# Findings — Operit Custom Platform Research recon (2026-10-28)

Everything below was verified against the working tree or the running dev stack, not assumed.

## 1. LMS surface — the removal target

**The app is large.** `backend/apps/learning/` ≈ **17,541 lines of Python across ~100 files**:
models (courses, enrollment, payments, progress, certificate, quiz, wishlist, notes),
managers, site services, site views (`cart`, `courses`, `enrollment`, `lessons`, `payments`,
`certifications`), viewsets, API, `wagtail_hooks.py`, `templatetags/lms_tags.py`,
`components.py`, 3 migrations, and management commands (`load_course_fixtures`,
`seed_courses_i18n`, `populate_*`).

**Templates:** `backend/apps/learning/templates/lms/**` and `assets/templates/lms/**` —
courses, learning, certification, transactions, LMS emails, LMS blocks (~40+ files).

**18 dependent backend modules outside the app:**
```
backend/settings/base.py
backend/apps/urls.py
backend/apps/core/{routes.py,api/urls.py,site/components.py,views/courses.py}
backend/apps/core/management/commands/{populate_content.py,populate_courses.py}
backend/apps/pages/pages/landing_api.py
backend/apps/pages/products/services/cart_service.py
backend/apps/pages/products/views/cart.py
backend/apps/pages/profile/views/{__init__.py,courses.py,dashboard.py,notes.py}
backend/apps/pages/urls.py
backend/apps/pages/accounts/managers/  + management/managers/enrollments.py
backend/apps/pages/accounts/models/__init__.py
```

**Fixtures:** only 6 rows of `lms.coursespage` sit in `assets/fixtures/dump-data.json`, but the
**live dev DB has `lms_course`, `lms_specialization`, `lms_coursecategory`, `lms_enrollment`,
`lms_course_categories`** — visible in the dev-server SQL log. Course content is loaded by a
separate path (`load_course_fixtures` / `assets/fixtures/*`), so the dump and the loader must
both be handled.

**Frontend (28 files):** `pages/courses/index.astro`, `pages/courses/[slug].astro`,
`pages/profile.astro` (learning dashboard), `CourseSlider.astro`, plus references in
`HomeSlider`, `CTA`, `FAQ`, `Hero`, `OutcomeFramework`, `Footer`, `Header`, `Layout`,
`lib/api.ts`, `lib/runtime-locale.ts`, `lib/store/*`, and specs
`e2e/courses.spec.ts`, `e2e/locales.spec.ts`, `e2e/reveal.spec.ts`, `e2e/site.spec.ts`.

**Backend tests touching learning/courses:** 5 files under `backend/tests/`.

## 2. Payments — two parallel stacks (key architectural finding)

**Gateway layer** `backend/apps/domain/services/commerce/payments.py`:
- `PaymentGateway` (ABC) with `create_payment_intent`, `capture`, `refund`, `verify_webhook`.
- `StripeGateway` — **real** Stripe `PaymentIntent` via the `stripe` package (**installed: 16.0.0**,
  declared `stripe>=10` in `backend/pyproject.toml`). Falls back to a mock response when
  `STRIPE_SECRET_KEY` is unset — that fallback is a production risk.
- `PayPalGateway` — **mock only**: returns `mock_paypal_order_id` / mock approval URL, no SDK
  installed, no `PAYPAL_*` setting anywhere.

**View layer exists twice** — `apps/domain/site/payments.py` (170 lines) *and*
`apps/domain/site/views/payments.py` (178 lines) hold near-identical
`BasePaymentInitView`, `StripeInitView`, `PayPalInitView`, `CartStripeInitView`,
`CartPayPalInitView`, `StripeWebhookView`. `StripeWebhookView._handle_course_enrollment` is
**course-coupled**, i.e. it must be rewritten for event registrations.

**Stub registry** `backend/apps/learning/management/services/payment_providers.py` — Stripe /
PayPal / Paymo providers that consistently raise `PaymentException(... stub)`; the docstring
admits the real implementations are missing. Also a Stripe stub in `core/site/components.py`
with "TODO: Actual Stripe payment intent creation".

**Models (in `apps/learning/models/payments.py`)** — `PaymentTransaction` (OneToOne enrollment,
provider, transaction_id, amount, currency, status, payment_method, metadata JSON,
webhook_verified, timestamps, completed_at), `PaymentRefund`, `PaymentWebhookLog` (provider,
event_id, event_type, payload JSON, verified, processed, error_message). Good shape; the
`enrollment` OneToOne is what must become a registration target.

**Settings gap:** no `STRIPE_*` / `PAYPAL_*` keys in `backend/settings/*.py` and none in
`.env.example`. `core/forms/billing.py` offers a `('paypal','PayPal')` choice;
`core/schemas/enrollment.py` defaults `provider: str = "stripe"`.

## 3. Events — no registration exists at all

**Three event models, unreconciled:**
| Model | Location | Role |
|---|---|---|
| `EventPage` | `apps/content/models/pages/events.py` | Wagtail page (editor-managed) |
| `Event`, `EventTranslation` | `apps/handlers/models/manage/event.py`, `.../event_translation.py` | Snippet + i18n |
| `Event` | `apps/content/models/blog.py` | Search-indexed |

Views/viewsets: `apps/pages/events/viewsets.py`, `apps/pages/accounts/viewsets.py`,
`apps/domain/blocks/pages/event.py`. Templates: `backend/apps/templates/events/main.html`,
`.../includes/events_grid.html`, `assets/templates/pages/events/event_page.html`.

**There is no `EventRegistration` / `Attendee` / `Ticket` model anywhere** — searching the whole
backend finds none. Registration, capacity, waitlist, reminders, and receipts are all
unimplemented, so Phases 2–4 are net-new build, not a repair.

Frontend `/events/` (`events.astro`) is informational: `PageHeader` + `EventCard` list, CTA
pointing at `/contact/`. No event detail route.

## 4. Brand — rename footprint

- `Env/_site.yml`: `WAGTAIL_SITE_NAME: Operit Custom Platform Research`, `FUSION_SITE_NAME`,
  `FUSION_COMPANY_NAME`, `FUSION_CREATOR_NAME: Operit Custom Platform Research Team`, primary `#E61919`,
  secondary `#008080`, `WAGTAILADMIN_BASE_URL: https://custom-platform-research.com`, CORS origins.
- `backend/settings/site.py`: `WEBSITE_NAME` (`operit-custom-platform`), `WAGTAIL_SITE_NAME` fallback,
  `DEFAULT_FROM_EMAIL`, `FUSION_*` fallbacks.
- **144 files** match the old name case-insensitively (23 accounts templates, 15 frontend
  pages, 8 registration templates, 6 settings/backend, 4 fixtures, `scripts/data`, `configs`).
- The **public Astro shell rebrand to Operit Custom Platform Research** was completed on the frontend side
  in this pass (site config fallbacks, Astro `<title>`/meta fallbacks, shell root ids,
  page headers/eyebrows, hero/evidence labels, home slider, event card placeholder, FAQ
  defaults, OutcomeFramework signals/questions, PageHeader rail mark, CertificateCard/CounterCard
  block comments and default issuer copy, LoginModal account line, Footer/Header/Layout shell
  wording, localization module headers, API doc comments, SCSS/Sass comment headers, and the
  favicon wordmark). The **backend/Django runtime brand expression is intentionally unchanged**
  in this pass (Env/_site.yml, settings site fallbacks, registration/account email templates,
  fixtures, `DEFAULT_FROM_EMAIL`) — those remain the production Operit Custom Platform Research expression and are
  only renamed if a later task explicitly extends the rebrand to the server pack.
- Runtime identity (`operit-custom-platform` container/image/`WEBSITE` value) must **not** change —
  AGENTS.md treats paths and runtime identity as separate concerns.

## 5. Language switcher (design enhancement target)

`frontend/src/components/ui/LanguageSwitcher.astro` — 343 lines, Alpine-driven, stable class
contract: `lang-switcher`, `lang-trigger`, `lang-flag`, `lang-code`, `lang-chevron`,
`lang-dropdown`, `lang-option`, `lang-native`, `lang-check`. Seven locales: en, fr, de, es,
ar, pt-br, sv (with flags and `dir`). Enhancement must stay inside this contract so existing
specs and the runtime-locale sync keep working.

## 6. Chat widget — service research

- **gravity_index** search for an embeddable chat bubble returned **no recommendation**; the
  Support category holds Chatwoot (`CHATWOOT_URL`, `CHATWOOT_API_ACCESS_TOKEN`), Crisp
  (`CRISP_IDENTIFIER`, `CRISP_KEY`), Intercom, Zendesk, Freshdesk, Front, Help Scout.
- **Market check (web):** Tawk.to — genuinely free, unlimited agents; Crisp — flat price, best
  for small teams; Chatwoot — open source, self-hostable, free tier ~2 agents; Tidio and
  HubSpot free tiers also viable.
- **Plan:** ship one `ChatBubble.astro` + a config module with every option commented and one
  `PUBLIC_CHAT_PROVIDER` env var selecting; default off; load only after cookie consent.
  Because the request is a widget on a medical site, the recommended default is **Tawk.to**
  (free) with **Crisp** as the paid upgrade and **Chatwoot** when self-hosting is required.

## 7. Skills

`find-skills` leaderboard + `npx skills find`:
- `wshobson/agents@stripe-integration` (13.5K) — directly relevant to Phases 1/3.
- `vercel-labs/agent-skills@web-design-guidelines` (791K) — already available in this repo.
- `nextlevelbuilder/ui-ux-pro-max-skill@ui-ux-pro-max` (418K) and
  `addyosmani/agent-skills@frontend-ui-engineering` (68.7K) — relevant to Phase 8 polish.
- Nothing exists for "remove LMS" or "rebrand", and no credible chat-widget skill (hits were
  product-specific, e.g. Salesforce). Those are done directly.

## 7B. Cleanup findings (this pass)

- `frontend/public/` had leftover decorative favicon debris (additional bitmaps/icons/apple-touch/manifest-family files) beyond the focused `favicon-enhanced.svg`; they were removed, leaving only `favicon-enhanced.svg`, `static/css/fusion.css`, and `static/images/ctc-logo.svg`.
- The working tree carried scaffold debug/review helpers (`frontend/dbg*.mjs`, `frontend/verify-contact-locales.mjs`, `frontend/preview-visual.mjs`, `frontend/copy-review.tmp.mjs`, and several imported `frontend/dist/` HTML preview artifacts) plus scaffold e2e/tooling stubs (`frontend/e2e/locales.spec.ts`, `frontend/tests/e2e.test.mjs`, `frontend/tests/section-placement.test.mjs`); those were removed as unfocused product artifacts.
- The profile-server nav/authoring shell text (`NAV_MENU_TITLE`, section labels, empty states, move-confirmation step legend, registrations page title) was harmonized to the Operit Custom Platform Research rebrand expression used on the profile server routes, not to page-name labels such as "Profile Settings" / "My Account" / "Registrations".
- A filename-level sweep (`git ls-files --error-unmatch`) was used to confirm which frontend pages were still in flux before any patch attempt; files already tracked in HEAD with no local diff were left untouched rather than overwritten.
- The author-time stylesheet token drift (`--fuel-*`, `--fusion-primary`) and leftover scaffold brand tokens (`Universal_scaffold`, `Orbit`, `v13-skeleton`) were confirmed absent from `frontend/src/` before claiming the CSS rebrand step done.

## 8. Environment notes

- Dev stack is up: Django on `:8000` serving `/admin/`, `/apis/auth/status/`,
  `/apis/content/languages/`, `/api/courses/`; frontend on `:3001`.
- Live log shows 404s for `/media/original_images/img-30.jpeg` — a broken image reference to
  fix opportunistically (not part of the plan's phases).
- Playwright **can** run here: the cached runner 1.49.1 with chromium build 1148 works on
  this macOS 12 host. Runner 1.62.1 (which needs macOS 13+) was never the installed one.
  Use `E2E_FRONTEND_URL=http://127.0.0.1:3003 E2E_BACKEND_URL=http://127.0.0.1:5071
  npx playwright test`.
- The local Astro dev server must be started with
  `PUBLIC_BUILD_API_URL=http://127.0.0.1:5071 DEV_API_TARGET=http://127.0.0.1:5071
  PUBLIC_ENABLE_BACKEND=true`; without it `PUBLIC_BUILD_API_URL` falls back to
  `https://structa.cloud` and every dynamic `/events/<slug>/` route 404s after 10 s.
  Any spec that spawns its own dev server (the chat-consent variant spec) has to pass the
  same env or each probe aborts before the first render finishes.

## 9. Events + slider findings (2026-11-04)

- `landing_api` serialized event rows from a **different** event model shape than the card
  contract: no `slug`, no state fields. Cards silently fell back to `/contact/`, which made a
  serialization bug look like a routing bug. Fixed in `apps/pages/pages/landing_api.py`.
- The seeded events fixture had no `slug` values at all; the detail route could not resolve
  even after the serializer fix. All five events now carry one.
- `EventCheckout` treated "a pending registration exists" as "the seat is held", so a paid
  event hid the booking form it needed to show the payment step. `paying` + `seatHeld`
  separate membership from payment.
- `HomeSlider` gated its controls on `total > perView`. The seeded hero is a 2-up desktop
  strip, so no arrows or dots were rendered anywhere — including on phones, where the client
  collapses to one slide per view and slide 2 became unreachable. Gate on the slide count
  instead and hide the controls only while `maxStart() === 0`.
- `e2e/hero-evidence.spec.ts` was guarding `/services/`, which renders neither the hero
  evidence panel nor the gallery (the home hero renders the panel, the about hero the
  gallery). Retargeted to `/` rather than deleting the guard.
