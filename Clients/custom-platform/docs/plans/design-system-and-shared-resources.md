# Design system & shared resources

> **Status:** Maintained reference — shared chrome, tokens, motion and admin theme landed; four design gaps stay open (§4)
> **Owner:** custom-platform product team
> **Scope owner:** the custom-platform product (unified Structa: landing shell + LMS)
> **Canonical path:** `Clients/custom-platform/`
> **Branch:** `generic` · **Last updated:** 2026-11-23
> **Tags:** `#custom-platform` `#design` `#tokens` `#partials` `#assets` `#shared`

This plan closes the design half of the product plan: it names **where every
shared design resource lives**, which surface owns it, and what is still
missing. It exists because the same UI is rendered twice (Django/Wagtail and
Astro), so a design decision that is not recorded against a shared resource gets
implemented twice and drifts.

Nothing here is new scope. It is the inventory and the open list for the design
work already described in [`README.md`](README.md) §2.2, §3 and §11, and in
[`webinars-accounts-language.md`](webinars-accounts-language.md) W5/W6.

## 1. Shared resources — where they live

| Resource | Path | Owns | Consumers |
|---|---|---|---|
| Design tokens + Tailwind entry | `frontend/src/styles/globals.css` | Tailwind 4 layer, Fusion tokens, `.dark` variant | Every Astro page; compiled to `assets/static/css/fusion.css` |
| Compiled product CSS | `assets/static/css/fusion.css` | Generated stylesheet served by Django | Django road |
| Learning surface CSS | `assets/static/css/learning.css` | Course/webinar-specific rules | Django road |
| Admin theme | `assets/static/css/admin_theme.css` + `backend/core/wagtail_hooks.py` | One colour theme for every Wagtail admin | Editors |
| Astro UI primitives | `frontend/src/components/ui/*.astro` | Button, Card, Modal, Toast, Accordion, Skeleton, ContentError, Breadcrumb, CookieConsent, ThemeToggle, LanguageSwitcher, BrandMark, … | Astro road |
| Django chrome partials | `backend/apps/pages/templates/pages/partials/*.html` | `header.html`, `footer.html`, `header_cart.html`, `cart_badge.html`, `cart_badge_anchor.html`, `language_switcher.html`, `breadcrumbs.html`, `profile_panel.html`, `profile_tabs.html`, `skeleton.html`, catalog partials | Django road |
| Section content partials | same directory | `page_content.html`, `home_products.html`, `course_catalog.html`, `shop_catalog.html`, `brand_content.html`, `stack_links.html`, `about_subnav.html` | Django road + HTMX fragments |
| Icon contract | `backend/apps/content/icons.py` + `content_icons` templatetag | Semantic key → SVG path data (`shield`, `chart`, …) | StreamField card blocks |
| Motion contracts | `frontend/src/fusion/reveal-net.ts`, `frontend/src/fusion/index.ts`, `html.fusion-motion-ready` | `.reveal` → `reveal-visible`, `[data-fusion-reveal]` → `is-revealed`, re-scan after HTMX swaps | Both roads |
| Shared JS bundles | `libs/django-fusion/js/fusion-js/src` via the `@fusion` alias | HTMX wrapper, fragments, SSE, reveal, theme | Astro + Django |
| Component/asset pipeline | `libs/django-fusion` (`plugins/webpack/tolerant.py`, `comp` tags) | Tolerant bundle loading, `{% comp %}` registry | Both roads |
| Cross-product config | `Clients/configs/Env/*` + `Clients/configs/base/*` | Env cascade, middleware/auth/cache/database/asset settings | Every `Clients/` product |
| Shared static/locale/media | `Clients/assets/{static,locale,media}` | Assets that are not product-specific | Every `Clients/` product |
| Contracts of record | [`../fragments.md`](../fragments.md), [`../islands.md`](../islands.md), [`docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md`](../../../../docs/plans/custom-platforms/mahmoud/devops-custom-platforms-render-flow-parity.md) | What a fragment, an island and a render road may return | Both roads |

Rules that follow from the table:

- Edit the **source** (`globals.css`, `.astro`, `.html`, `.ts`), never the
  generated `fusion.css`, `app.js` or `backend/assets/static/bundles/`.
- A design decision that affects both roads lands in **two** files in one
  change: the Astro component and the Django partial. The only exception is
  chrome that is now data-driven (navigation, footer groups) — that lives in
  Wagtail, not in either template.
- Product-specific SCSS/CSS/JS/images stay inside `Clients/custom-platform/`.
  Only genuinely cross-product pieces go to `Clients/assets/` or
  `Clients/configs/`.

## 2. What is shared and already consistent

| Area | State | Evidence |
|---|---|---|
| Navigation | ✅ one owner | `NavigationMenu`/`NavigationLink` in `apps/content/models/navigation.py`, served by `/apis/navigation/`; templates loop it instead of hardcoding links |
| Header chrome | ✅ shared | `BrandMark.astro` + brand-mark lockup in `header.html`; cart and language switcher in their own partials (`be846e91`) |
| Language switcher | ✅ shared | `language_switcher.html` and `LanguageSwitcher.astro` both POST `setlang` and reload |
| Newsletter states | ✅ shared contract | busy/error/success in `apps/pages/api.py`, `footer.html`, `Footer.astro` (`c025e909`) |
| Icons | ✅ shared | `apps/content/icons.py` resolves a key to path data; no raw SVG in content rows (`c17a5320`) |
| Reveal/motion | ✅ shared | `reveal-net.ts` re-scans after every HTMX swap; 8/8 unit tests |
| Admin theme | ✅ shared | `admin_theme.css` + `core/wagtail_hooks.py` |
| Theme toggle | ✅ | `ThemeToggle.astro` + `.dark` token variant in `globals.css` |
| Error/empty rendering | ✅ | `ContentError.astro` replaces the deleted synthetic seed rows; outages never render invented content |

## 3. Design surface inventory (what a page is made of)

- **Chrome:** header (brand mark, nav, cart badge, language switcher, profile
  panel), footer (groups, newsletter), cookie consent, back-to-top.
- **Sections:** StreamField blocks rendered by `page_content.html` and their
  Astro counterparts (hero, outcome framework, features, blog section, pricing,
  gallery, prompt phase, preview mock).
- **Lists:** `course_catalog.html` (webinars), `shop_catalog.html`,
  `home_products.html`, blog listing.
- **Learning surface:** course detail, curriculum, progress, profile learning
  tab, certificates.
- **Account surface:** login modal, profile settings, moderation queue, private
  tabs.
- **States:** skeleton/loading, empty, error, busy, success, unauthorised.

## 4. Open design work

These are the design items still open across the product plans. Each is already
tracked in a workstream; this table is the single place to see them together.

| # | Item | Why it is open | Plan of record |
|---|---|---|---|
| D1 | **Shared listing component** for `blog/` and `webinars/` | Product decision needed: one grid with a "From the blog" strip vs a shared list primitive used by both pages. No shared component exists yet | webinars plan §7.2 "Listing merge" |
| D2 | **Remaining `x-show` panels** | Only the language panels were converted; the other `x-show` surfaces recorded in the plan are untouched | webinars plan W6.2.6 |
| D3 | **Public profile card + private-tab cache contract** | Tabs and moderation exist; no public card component and no documented cache contract for private tabs | webinars plan W5 |
| D4 | **Page-copy translations** | `content_pagetranslation` has 0 rows, so design copy is English-only on the page road even though the catalogue is localised | webinars plan W6.2.1 |

D1 and D3 need a decision before code; D2 is mechanical but wide; D4 is content
work, not design work.

## 5. How to change a shared design resource

```bash
cd Clients/custom-platform

# tokens/classes → compile the Django stylesheet
make css                      # globals.css → assets/static/css/fusion.css

# JS/behaviour → rebuild bundles, never hand-edit assets/static/js
npm install && npm run build

# checks that cover the design surface
cd frontend && npm run check && npm test
cd .. && make check
```

Then re-run the cross-road text check (`make parity`, both servers up) when the
change alters copy or chrome, and view the affected page on both roads. A design
change is not verified by `astro check` alone.


## Follow-ups from rebrand sweep — 2026-11-23

**Completed via rebrand sweep:**
- /brand/ grid now populated with two Operit identity boards (Operit POS + Operit CRM)
- `brand_spec.py` fixed (removed duplicate `operit-pos` key + indentation error)
- `get_brand_boards()` now returns 2 boards from product cards
- All 5 public defaults rewritten: Hero.astro, index.astro, 404.astro, about/services.astro, blog/[slug].astro
- All build/checks pass: npm run build (37 pages), npm run check (0 errors), manage.py block_coverage (84/84)

**Design items still open (D1–D4, unchanged):**
- D1: Shared listing component for `blog/` and `webinars/` — product decision needed: one grid with "From the blog" strip vs shared list primitive
- D2: Remaining `x-show` panels — only language panels were converted; other `x-show` surfaces (~17 components) untouched
- D3: Public profile card + private-tab cache contract — tabs and moderation exist; no public card component or documented cache contract
- D4: Page-copy translations — `content_pagetranslation` has 0 rows, design copy is English-only on page road

The two-road change rule remains: any design decision affecting both Astro and Django roads must land in both the Astro component and the Django partial in one change. Chrome that is data-driven (navigation, footer groups) lives in Wagtail, not in either template.
