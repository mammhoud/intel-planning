# Theme restyle — both roads, both projects, from `platform/assets/theme`

> **Status:** New plan of record (2026-11-23). Nothing is restyled yet.
> **Owner:** platform + custom-platform frontend/backend
> **Theme source of truth:** `Clients/platform/assets/theme/` — Lexend / UniStudio template,
> `package.json` `lexend@4.0`, `CHANGELOG` v1.5.0, 71 demo pages in `src/main/`, 97 SCSS files,
> tokens in `src/assets/scss/theme/common/config.scss`.
> **Scope:** the **public site** of both projects, on **both render roads** — the Astro
> frontend and the Django/Wagtail templates that compile to `assets/static/css/fusion.css`.
> The FlyonUI admin workspace is excluded (see `platform-components-profile-admin.md` §7.5).
> **Tags:** `#design-system` `#theme` `#tokens` `#astro` `#django` `#rtl` `#restyle`

---

## 1. Decision and hard rules

Decision: the theme in `platform/assets/theme` is the **design source**; the two applications
are **clones** of it, not independent interpretations. A restyle wave changes tokens and
primitives first, then pages, and never the other way round.

Hard rules:

1. **One token set, two roads.** `frontend/src/styles/globals.css` stays the single source for
   both the Astro build and the backend's `fusion.css` (it already declares the `@source`
   directives that scan `backend/apps/**/templates/` and `assets/templates/`). Editing
   `fusion.css` by hand is a bug.
2. **No raw colour in a component or template.** `#hex` in `frontend/src/components`,
   `frontend/src/pages`, `backend/apps/**/templates` or `assets/templates` fails the gate
   (§8). Tokens only; `fill="currentColor"` is the one exception.
3. **Logical properties only** (`ms/me/ps/pe/start/end`) so the Arabic catalogue mirrors
   without a second stylesheet. The theme ships LTR/RTL variants (`index-*-rtl.html`) — use
   them as the reference, not as a separate build.
4. **The theme is read, not vendored.** Nothing is imported from `assets/theme` at build
   time; values are copied into tokens and primitives with a note of the source file.
5. **Both projects restyle on the same contract**, but they keep their product identities:
   `platform` carries the Operit product palette, `custom-platform` keeps its `--brand-*`
   accents (operit / structa / operit / vresume / operit-custom-platform) on top of the same base.
6. **Waves are reversible.** Each wave is one commit-sized change with a visual check on the
   two roads, so a rejected wave is reverted alone.

---

## 2. Measured baseline (2026-11-23)

| Check | How | Result |
|---|---|---|
| Theme demo pages | `ls assets/theme/src/main` | **71** (17 home layouts, shop/cart/checkout/product, blog ×10, about/team/career/faq/services/privacy/terms, sign-in/up/reset, 404, coming-soon, components) |
| Theme SCSS | `find src -name '*.scss'` | **97** — `core-bs/bootstrap/` primitives (button, card, table, tab, modal, form, alert, dropdown, pagination, breadcrumb, accordion, offcanvas, navbar, notification, search, slider, lightbox, label, link, list, type, heading), `theme/` (11 numbered themes + `common/`) |
| Theme tokens | `theme/common/config.scss` | primary `#1E9579`, secondary `#F5EEE9`, tertiary `#DDFF9A`, gray `#45454C`, `radius: 4px`, button `radius: 0`, border `1px rgba(131,131,131,.25)`, body 400 / heading 700, `$heading-font-spacing: -4`, type scale display-4 → h6 |
| Theme typeface | `config.scss` vs `frontend/src/styles/globals.css` | **Mismatch:** the theme declares `Sunsive` as primary/secondary/tertiary; the platform clone self-hosts **Lexend** (four weights from `public/fonts/lexend`). Resolve in W0 (§3.4) |
| Astro components, both projects | `frontend/src/components` | platform **46** files (13 blocks, 31 ui, 2 layout); custom-platform comparable tree |
| Raw hex in components | `grep -rnoE '#[0-9a-fA-F]{3,6}'` | platform **27** in components (**63** including pages); custom-platform **31** in components |
| Frontend token files | `ls frontend/src/styles` | one `globals.css` per project; both define `--fu-*` and both already note the Lexend palette, but with **different base values** (custom-platform paper `#FCFCFA` + link blue `#0B57D0`; platform paper `#FDFCFB` + teal primary) |
| Shared SCSS | `assets/styles/**` | the same 20-file component/layout tree exists in both projects (`_buttons`, `_cards`, `_forms`, `_accordion`, `_badges`, `carousel`, `code-block`, `newsletter`, `timeline`, `video`, `toast`, `_skeleton`, `_reveal`, header/footer/container/grid/sections) |
| Backend render CSS | `backend/…/assets/static/css` | `fusion.css` (compiled from the frontend `globals.css`), `admin_theme.css`, `learning.css` |
| Backend templates | `backend/apps/**/templates/`, `assets/templates/` | no project-level `backend/templates/`; every block/page template lives under an app or the shared assets tree |

Two consequences worth stating plainly: the clone has **already drifted** from the theme in
two places (typeface, base palette), and the two projects have drifted from **each other**
while claiming the same design language.

---

## 3. The token contract (v2)

### 3.1 Base palette

Taken from `config.scss`, expressed as HSL triplets so the existing `hsl(var(--fu-*))`
usage keeps working:

| Token | Value | HSL triplet | Theme source |
|---|---|---|---|
| `--fu-primary` | `#1E9579` | `166 66% 35%` | `$config.color.primary` |
| `--fu-secondary` | `#F5EEE9` | `26 50% 95%` | `$config.color.secondary` |
| `--fu-tertiary` | `#DDFF9A` | `80 100% 80%` | `$config.color.tertiary` |
| `--fu-gray` | `#45454C` | `240 5% 28%` | `$config.color.gray` |
| `--fu-paper` | `#FDFCFB` | `40 25% 99%` | page field (platform clone) |
| `--fu-ink` | `#45454C` → `#22221F` | `240 5% 28%` / `45 6% 12%` | body text from theme gray, heading darker |
| `--fu-line` | `rgba(131,131,131,.25)` | `0 0% 51% / .25` | `$config.border-color` |

`--fu-link` stays semantic but resolves to `--fu-primary` on platform and keeps the
hypermedia blue on custom-platform (a documented identity difference, not drift).

### 3.2 Shape, type, spacing

| Token | Value | Source |
|---|---|---|
| `--fu-radius` | `4px` | `$config.radius` |
| `--fu-radius-button` | `0` | `$config.button.radius` |
| `--fu-border` | `1px` | `$config.border-size` |
| `--fu-font-body` / `--fu-font-heading` | one family, weights 400 / 700 | §3.4 |
| `--fu-tracking-heading` | `-0.04em` | `$heading-font-spacing: -4` |
| `--fu-type-display-4 … h6` | 4.5rem/1 → 1rem/1.2 | `$config.sizes.heading` |
| `--fu-space-4xl` | `6rem` | `$config.sizes.spacing.4xl` |
| `--fu-container-pad` | `32px` | `$container-padding-x` |

### 3.3 Dark mode

The theme enables dark mode (`$enable-dark-mode: true`) and the clones drive it from `.dark`
on `<html>` (not OS preference). Dark is a derivation, not a second palette: paper →
`hsl(45 6% 8%)`, ink → `hsl(45 20% 93%)`, primary lightened to `166 55% 45%` for contrast,
tertiary dimmed to `80 60% 70%`. Every new token ships **both** values in W0-2.

### 3.4 Typeface resolution (W0 decision)

The theme declares `Sunsive`; platform self-hosts `Lexend`. Three options, with a
recommendation:

| Option | Effect | Verdict |
|---|---|---|
| A. Keep Lexend everywhere | Zeros the mismatch in one line; Lexend is already self-hosted and metrically close | **Recommended** — record in `config.scss`'s clone note |
| B. Adopt Sunsive | Matches the theme exactly; needs font files copied for Arabic + Latin and licence confirmation | Only if the licence covers redistribution |
| C. Per project | platform Sunsive, custom-platform Lexend | **Rejected** — two identities for one design language |

Either way the Arabic fallback is explicit (`'IBM Plex Sans Arabic'`), because the theme's
own config names it and RTL pages must not fall back to a serif.

---

## 4. Theme primitive → component mapping

The theme's `core-bs/bootstrap/` is the checklist. "Astro" is the component that must exist;
"Django" is the template/partial that renders the same surface on the Fusion road.

| Theme primitive | Astro today | Action | Django today | Action |
|---|---|---|---|---|
| `button` | `ui/Button.astro` (variant/size) | extend to `tone`/`loading`/`iconOnly`, radius 0 | `components/button.html` | align classes, one partial |
| `card` | `ui/Card.astro` | add `surface`, `interactive`, media slot, radius 4 | `components/card.html` | same three options |
| `alert` | — | **create** `Alert` | — | **create** partial |
| `accordion` | `ui/Accordion.astro` | add `bordered`/`flush`, `multiple` | `_accordion.scss` only | create partial |
| `tab` | — | **create** `Tabs` | — | **create** partial |
| `table` | — | **create** `DataTable` | — | **create** partial |
| `pagination` | — | **create** `Pagination` | partial exists? verify | align |
| `breadcrumb` | `ui/Breadcrumb.astro` | collapse-on-mobile, chevron/slash | `breadcrumbs.html` | align |
| `dropdown` | header-specific | **create** `Dropdown` | header inline | use the partial |
| `form` | per-page inputs | **create** `Field` + `Input`/`Select`/`Textarea`/`Checkbox`/`Radio`/`Switch`/`FormError` | `_forms.scss` only | create partials |
| `modal` | `ui/Modal.astro` | sizes, drawer direction, focus trap | — | create partial |
| `notification` | `ui/Toast.astro` | queue API | — | create partial |
| `offcanvas` / `navbar` | `Header.astro` | extract `NavItem`, `Drawer` | `header.html` | share markup |
| `label` | ad-hoc tags | fold into `Badge` | block templates | same |
| `search` | `ui/SearchBar.astro` | combobox | — | partial |
| `slider`, `lightbox` | `VideoEmbed`, `blocks/Gallery` | defer | — | defer |
| `heading`, `type`, `text`, `link`, `list`, `grid`, `spacing` | Tailwind utilities | document in the style guide, no component | prose utilities | document |

Rule from the platform plan §3 applies to both projects: `data-variant` / `data-tone`
attributes alongside classes, so tests and CSS never depend on Tailwind class names.

---

## 5. Restyle waves

| Wave | Work | Touches | Exit criteria |
|---|---|---|---|
| **W0-1** | Token contract v2 in both `globals.css` files, dark derivation, typeface decision (§3.4) | `frontend/src/styles/globals.css` ×2 | both builds compile; tokens render identically on both roads; contrast pair table checked |
| **W0-2** | Tokenise every raw hex (platform 63, custom-platform 31 in components + pages) | components, pages, `assets/styles/**` | `grep` gate green (§8) |
| **W1** | Primitives from §4: create the missing ones, extend the existing, one API | `frontend/src/components/ui/*`, `backend/.../templates/components/*` | every primitive has a states page (`/style-guide/` internal route) and a test |
| **W2** | Shell: header, nav, footer, container, section rhythm | `components/layout`, `header.html`, `footer.html`, `_header/_footer/_container/_sections` | both roads pixel-close; mobile drawer keyboard-operable |
| **W3** | Blocks: hero, features, pricing, testimonial, logo wall, CTA, FAQ, stats, team, gallery, contact | `components/blocks/*`, `assets/templates/blocks/*`, `apps/content/templates/blocks/*` | every block renders on both roads from the same `value` contract |
| **W4** | Pages: apply W1–W3 per the §7 matrix | `frontend/src/pages/*`, `apps/pages/templates/*`, Wagtail page templates | page-by-page visual sign-off at 360/768/1440 |
| **W5** | Django road parity: same tokens, same partials, `fusion.css` rebuilt | backend templates + `make css` | `/` and one inner page are visually equivalent on :8074 and Astro |
| **W6** | RTL pass: logical properties, Arabic catalogue, mirrored nav | both roads | `?lang=ar` mirrors with no horizontal overflow at 360 px |
| **W7** | Admin leftovers: Wagtail `admin_theme.css`, `learning.css` token alignment (FlyonUI excluded) | `assets/static/css` | admin readable, contrast ≥ 4.5:1 |
| **W8** | Motion & polish: reveal cadence, hover states, skeleton | `_reveal.scss`, `_skeleton.scss`, `ui/*` | reduced-motion honoured; no CLS regression |

W0–W1 are the same work as the platform plan's P0. Run them once, in the platform project,
then port the tokens to custom-platform in the same wave.

---

## 6. The Django road (why it is not a second restyle)

`globals.css` is compiled twice: by Vite for Astro, and by `@tailwindcss/cli` into
`assets/static/css/fusion.css` for Django. The `@source` directives already scan
`backend/apps/**/templates/` and `assets/templates/`, so a class used only in a Django
template is emitted. Therefore:

1. **Tokens are changed in one file** and both roads follow on the next build.
2. **Partials must mirror Astro primitives**, not invent markup. New UI = one Astro component
   + one Django partial with the same `data-*` attributes and class contract.
3. **Block templates are the shared surface.** A StreamField block renders through
   `apps/content/templates/blocks/*` on the Django road and through `components/blocks/*` on
   Astro; both consume the same `value` shape, so a restyle touches the pair.
4. **Regenerate, never hand-edit**: `make css`, then confirm `fusion.css` is the only change.
5. **Parity is measured**, not asserted: the same page on `:8074` and on the Astro build is
   screenshotted at one width and compared for token/structure drift (not pixel-diffing).

Backend files that need an explicit decision in W7: `assets/static/css/admin_theme.css` and
`learning.css` — either fold their colours into tokens or mark them legacy in place.

---

## 7. Page matrix

**custom-platform** (12 surfaces; restyled in W4/W5)

| Page | Sections | Notes |
|---|---|---|
| `/` | hero, logo wall, feature trio, use-case cards, stats, testimonial, CTA | the flagship; done first |
| `/services/` + `/services/benefits/` | subnav, benefit grid, comparison, CTA | shares `Tabs` |
| `/about/` + team/careers | intro, team cards, timeline, values | `timeline` SCSS exists |
| `/webinars/` + `/webinars/[slug]/` | catalogue grid, filters, detail hero, enrollment card | must stay usable with 3 items and with 30 |
| `/blog/` + detail | grid/list toggle, sidebar, article prose, related | prose styles from theme `type` |
| `/events/` + detail | calendar list, event card, registration form | form primitives needed |
| `/shop/` + cart/checkout | product grid, cart table, order summary | `DataTable` |
| `/pricing/` | plan matrix, FAQ | shared with platform |
| `/profile/` + tabs | tab shell, cards, forms | W1 dependency |
| `/contact/` | form + map + status | `Field`, `Alert` |
| `/brand/` | swatch boards | tokens become the content |
| 404 / search / i18n | empty states, RTL | W6 |

**platform** adds: `/pricing/`, `/pricing/[plan]/`, `/subscribe/*` (see the platform plan
§8.3), `/admin-app/*` (tokens only, FlyonUI classes), `/integrations/`, `/features/`,
`/changelog/`.

Order inside W4: home → pricing/subscribe → webinars/blog → shop → profile → the rest.

---

## 8. Verification gates

```bash
# 1. no raw colour outside tokens
! grep -rnoE '#[0-9a-fA-F]{3,6}' \
    frontend/src/components frontend/src/pages \
    backend/apps/*/templates assets/templates backend/apps/*/templates

# 2. backend CSS is generated, not edited
git diff --exit-code --ignore-all-space assets/static/css/fusion.css \
  || echo "fusion.css changed — confirm it came from globals.css"

# 3. both roads build
cd frontend && bun run check && bun run build
cd backend && make check && python manage.py test

# 4. RTL + overflow at 360 px (Playwright, @rtl tag)
bunx playwright test --grep @rtl
```

Plus, per wave: contrast pairs ≥ 4.5:1 for body text and ≥ 3:1 for large text; one `h1` per
page; visible focus ring on every interactive primitive; `prefers-reduced-motion` honoured;
no horizontal scroll at 360 px in LTR **and** RTL.

Visual evidence: one screenshot set per wave (home + one inner page, both roads, 360/1440),
stored next to the plan — that set is also what `PUB-08` in the testing plan requires.

---

## 9. Risks

| Risk | Why it bites | Mitigation |
|---|---|---|
| Two `globals.css` files drift further | They already disagree on paper and primary | W0-1 edits both in one commit; a token snapshot test compares the two `:root` blocks |
| Backend restyle lags the frontend | Django templates are the production road | W5 is a gate, not a follow-up: a wave is not done until both roads pass |
| Theme upgrade overwrites local edits | `config.scss` says "do not edit" | Values live in clone tokens with a source comment; never edit `assets/theme` |
| Font licensing | Theme fonts are bundled for demo use | §3.4 decides before any font is copied; keep the self-hosted set otherwise |
| Restyle breaks RTL late | Arabic catalogue is live | logical properties from W1; W6 is a gate, and `@rtl` specs run every wave |
| Big-bang rewrite | Unreviewable diff, broken routes | Wave-per-commit, page-per-commit inside W4, each with a screenshot |

---

## 10. Phases and effort

| Phase | Content | Exit |
|---|---|---|
| R0 | Tokens + typeface decision + hex tokenisation | gates 1–3 green, style-guide route exists |
| R1 | Primitives (§4 creates/extends) | every primitive has states + a test |
| R2 | Shell + blocks | both roads render the shell identically |
| R3 | Pages (platform first, then custom-platform) | matrix §7 ticked page by page |
| R4 | Django parity + RTL + admin leftovers | W5–W7 gates |
| R5 | Motion, polish, evidence | screenshot set + publish record |

Effort is expressed in waves, not hours: R1 is the only wave that adds files in volume; R3 is
the long tail and is parallelisable per page.

---

## 11. Skills

| Skill | Use |
|---|---|
| `.agents/skills/platform-theme-audit` | Compare the clone against `assets/theme` after every wave |
| `.agents/skills/component-structure-check` | Prevent layer inversions while primitives move |
| `.agents/skills/design-system-tokens` | Token naming, dark derivation, contrast pairs |
| `.agents/skills/website-screenshot` | The per-wave visual evidence set |
| `.agents/skills/playwright-best-practices` | `@rtl` and parity specs |
| `extract-design-system` (registry) | Only if tokens must be re-derived from the theme's compiled CSS |

Skill to create after R1: `theme-drift-report` — diff the two `globals.css` `:root` blocks,
list raw hex per project, and print the theme token table with any mismatch.
