# Platform — component variants, profile surface and the Operit admin panel

> **Status:** New plan of record (2026-11-23), extended 2026-11-23 with the platform-only
> FlyonUI workspace boundary (§7.5–§7.6), the POS/CRM subscription journey (§8.1–§8.5) and the
> restyle handoff (§16). Nothing in this document is built yet.
> **Owner:** platform (Lexend clone) product team
> **Scope:** `Clients/platform/` only. `custom-platform` components are **not** touched by this plan.
> **Theme source of truth:** `platform/assets/theme/` (UniStudio v1.5.0); tokens in
> `assets/theme/src/assets/scss/theme/common/config.scss`.
> **Tags:** `#platform` `#design-system` `#flyonui` `#admin` `#subscriptions`

---

## 1. Scope, interpretation and assumptions

| Term in the request | Read as | Why |
|---|---|---|
| "pos or ctm" | **POS** and **CRM** | Operit already sells POS / CRM / POS+CRM packages (master plan §15). |
| "kies" | **KIOSK** — self-service ordering/checkout | Confirmed against the repo on 2026-11-23, not a guess: `POS/cloud-server` ships `KioskSession` + `KioskCartItem`, a catalog feed and cart service (`apps/pro/services/kiosk.py`, migration `0016`) that checks out through the canonical `sale_checkout`, plus a touchscreen page (`archive/premium/frontend/src/pages/kiosk/index.astro`); `POS/plans/19-three-edition-product-matrix.md` row "Kiosk shell" grades it L1/L2/L0 as a **device** surface. It is **not** the `kiosk` branch type in `configs/backend/branches.yml`, which is a venue kind. |
| "flyonui as example of projects with admin panel" | FlyonUI is the **admin panel component library**, not a replacement for the site's Tailwind token layer | The public site must keep the Lexend `--fu-*` tokens; FlyonUI is CSS-first and Tailwind v4 compatible, so it can be scoped to the admin route group. |

Hard rules carried from the existing plan set:

1. **One design language.** New components consume `--fu-*` tokens (or their Lexend
   equivalents). No new hard-coded hex values.
2. **Platform only.** This plan changes `Clients/platform`. A component change that
   should also exist on `custom-platform` gets its own entry in the master register.
3. **Layers point down only** (`pages → layouts → components/layout → components/blocks →
   components/ui → types/lib`). Enforced by `.agents/skills/component-structure-check`.
4. **Theme is the source, the app is the clone.** Palette/type/radius checks run through
   `.agents/skills/platform-theme-audit`, never from memory.

---

## 2. Measured baseline (2026-11-23)

| Check | How | Result |
|---|---|---|
| Component files | `find frontend/src/components -name '*.astro'` | **46**: 13 `blocks/`, 31 `ui/`, 2 `layout/` |
| Layout shells | `ls frontend/src/layouts` | 1 (`Layout.astro`) |
| Pages | `find frontend/src/pages -name '*.astro'` | 39 |
| Hard-coded colours | `grep -rnoE '#[0-9a-fA-F]{3,6}' frontend/src/{components,pages}` | **63 occurrences**, in 4 component files (`blocks/CTA.astro`, `ui/CodeBlock.astro`, `ui/ThemeToggle.astro`, `ui/BrandMark.astro`) plus pages |
| Variant support | read `ui/Button.astro`, `ui/Card.astro` | `Button`: `variant` (primary/secondary/outline/white) + `size` (sm/md/lg). `Card`: `padding` (none/sm/md/lg) + `hover`. No shared variant helper |
| Profile surface | read `pages/profile.astro` | One Alpine component fetching `/apis/auth/status/`; no tabs, no billing, no integrations |
| Admin surface in the frontend | `grep -rn admin frontend/src/{pages,components}` | **none** — admin is Wagtail at `/admin/` on the backend |
| FlyonUI | repo-wide grep | **not installed anywhere** |
| Browser tests | `ls frontend/e2e` + `playwright.config.ts` | 11 specs, config present, `tests/learning-e2e.py` Selenium smoke |

The rest of the component × variant matrix is a **Phase 0 deliverable** (§12), not an
assumption: this pass measured only the two primitives named above.

---

## 3. The variant contract

Every primitive in `components/ui/` exposes the same three-axis API, so a page never
reaches for an ad-hoc class string.

```ts
// frontend/src/lib/variants.ts  (new; clsx + tailwind-merge are already dependencies)
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export type Tone = 'neutral' | 'primary' | 'accent' | 'success' | 'warning' | 'danger';
export type Size = 'xs' | 'sm' | 'md' | 'lg' | 'xl';

export function cx(...parts: ClassValue[]) {
  return twMerge(clsx(parts));
}

/** Map a variant name to its classes; unknown keys must fail the build, not render naked. */
export function variantMap<T extends string>(
  map: Record<T, string>,
  key: T,
  fallback: T,
): string {
  return map[key] ?? map[fallback];
}
```

Component props convention:

```ts
interface SurfaceProps {
  variant?: 'solid' | 'soft' | 'outline' | 'ghost' | 'link';
  tone?: Tone;          // neutral | primary | accent | success | warning | danger
  size?: Size;
  block?: boolean;      // w-full
  disabled?: boolean;   // or `href` omitted for anchors
  class?: string;       // escape hatch, merged last
}
```

Rules:

- **Tokens only.** Colour classes resolve from `--fu-*`; `#hex` in a component is a bug.
  Exception: inline SVG `fill="currentColor"` is allowed.
- **Logical properties.** `ms-*` / `me-*` / `ps-*` / `pe-*` / `text-start` — never
  `ml-*` / `mr-*` / `text-left` — so the Arabic catalogue mirrors without a second stylesheet.
- **`data-variant` / `data-tone` attributes** are emitted alongside classes so CSS and
  tests can target behaviour without depending on Tailwind's class names.
- **No new dependency** for variants. `clsx` + `tailwind-merge` already exist.
- **Focus + disabled + loading are part of every interactive primitive**, not an afterthought.

---

## 4. Theme → component coverage matrix

The Lexend template ships styles for the primitives below
(`assets/theme/src/assets/scss/core-bs/bootstrap/`). "Action" is what the platform needs.

| Theme primitive | Platform today | Action |
|---|---|---|
| `accordion` | `ui/Accordion.astro` | extend: `bordered` / `flush`, icon side, `multiple` |
| `alert` | — | **create** `Alert` (tone, dismissible, icon slot) |
| `background`, `color`, `blur` | `globals.css` tokens | no component; audit utility coverage |
| `breadcrumb` | `ui/Breadcrumb.astro` | extend: collapse-on-mobile, chevron vs slash |
| `button` | `ui/Button.astro` | extend to the §3 API (`tone`, `block`, `loading`, `iconOnly`) |
| `card` | `ui/Card.astro` | extend: `surface` (paper/card/sunken), `interactive`, `media` slot |
| `dropdown` | Header-specific markup | **create** `Dropdown` (trigger, align, sections, keyboard) |
| `form` | per-page inputs | **create** `Field`, `Input`, `Textarea`, `Select`, `Checkbox`, `Radio`, `Switch`, `FormError` |
| `grid`, `container`, `spacing`, `height`, `width`, `flex` | Tailwind utilities | no component |
| `heading`, `type`, `text`, `link`, `list` | prose utilities | no component; document in the style guide |
| `label` | ad-hoc tags | fold into `Badge` + `tag-marker` |
| `lightbox` | `ui/VideoEmbed`, `blocks/Gallery` | defer |
| `modal` | `ui/Modal.astro` | extend: sizes, `drawer` direction, focus trap test |
| `nav`, `navbar`, `offcanvas` | `Header.astro` | extract `NavItem`; **create** `Drawer` for mobile/admin |
| `notification` | `ui/Toast.astro` | add a queue API (`push({tone,message,timeout})`) |
| `pagination` | — | **create** `Pagination` |
| `search` | `ui/SearchBar.astro` | extend: combobox with async results |
| `section` | `blocks/*` | no component |
| `slider` | — | defer (no product use case yet) |
| `tab` | — | **create** `Tabs` (underline/pill, horizontal/vertical) |
| `table` | — | **create** `DataTable` (sortable head, sticky, empty state, row actions) |
| `avatar` (FlyonUI/theme asset) | — | **create** `Avatar` (image/initials, size, status dot) |
| `progress` / `status` | — | **create** `Progress`, `StatusDot` |

---

## 5. Component backlog

### P0 — foundation (blocks everything else)

| Component | Variant API | Used by |
|---|---|---|
| `Alert` | `tone` × `variant(solid/soft/outline)`, `dismissible` | forms, admin, profile |
| `Avatar` | `size`, `src`/`initials`, `status` | profile, admin, CRM |
| `Badge` | `tone`, `variant`, `dot` | admin tables, plan labels |
| `Tabs` | `variant(underline/pill)`, `orientation`, `modelValue` | profile, admin |
| `Table` | `density`, `striped`, `stickyHeader` | admin everywhere |
| `Pagination` | `variant`, `size`, `siblings` | admin lists |
| `Dropdown` | `align`, `width`, `closeOnSelect` | admin, header |
| `Drawer` | `side`, `size`, `persistent` | mobile nav, admin filters |
| `Field` + inputs | `size`, `state(default/error/success)`, `hint` | every form |
| `Progress` / `StatusDot` | `tone`, `size`, `indeterminate` | subscriptions health, jobs |

### P1 — composite blocks

| Block | Variants | Used by |
|---|---|---|
| `PricingMatrix` | `layout(columns/rows)`, `highlightPlan`, `billing(trial/monthly/annual)` | `/pricing/`, admin plan editor |
| `IntegrationGrid` | `columns`, `state(connected/available/error)` | admin integrations, profile |
| `WorkflowSteps` | `orientation`, `state(pending/running/done/failed)` | admin workflows |
| `StatCard` | `tone`, `trend`, `sparkline` | admin dashboard |
| `EmptyState` | `tone`, `action` | all admin lists |
| `DashboardShell` | `sidebar(collapsible)`, `topbar`, `density` | admin route group |

### P2 — designer surface

| Block | Notes |
|---|---|
| `CanvasSurface` | pan/zoom viewport, grid, node layer, edge layer, minimap, keyboard pan |
| `NodePalette`, `NodeInspector`, `EdgeEditor` | driven by the schema in §10 |

---

## 6. Profile surface

Target: one page, five tabs, deep-linkable, works signed-out, and shares primitives with
the admin panel.

| Tab | Route | Content | API |
|---|---|---|---|
| Overview | `/profile/` | identity, plan summary, usage at a glance, recent activity | `GET /apis/profile/summary/` |
| Subscription | `/profile/subscription/` | current plan, seats, renewal, invoices, upgrade/downgrade, cancel | `GET/POST /apis/billing/subscription/`, `GET /apis/billing/invoices/` |
| Integrations | `/profile/integrations/` | connected apps, connect/disconnect, per-connector status | `GET /apis/integrations/connections/` |
| Security | `/profile/security/` | email verification, password, MFA (allauth), sessions, delete account | allauth headless + `GET /apis/profile/sessions/` |
| Activity | `/profile/activity/` | audit events for the current user | `GET /apis/profile/activity/` |

Public/private split (mirrors the existing master-plan item C6):

- **Public:** display name, avatar, role badge, public bio.
- **Private:** email, MFA state, invoices, integrations, sessions. Every private field is
  server-filtered by `request.user`, never by a client-supplied id.

Acceptance: every tab renders signed-out (login call to action), loads signed-in,
survives a backend outage with the shell intact, and each tab is a separate spec in the
Playwright suite (§ testing plan).

---

## 7. Admin panel

### 7.1 Where the admin lives

| Option | Shape | Verdict |
|---|---|---|
| A. Theme Wagtail admin only | Customise `/admin/` CSS | **No** — Wagtail is editorial; subscriptions/devices/integrations are not page trees |
| B. Standalone Astro admin route group behind staff auth, Django as source of truth | `/admin-app/*` static shell + `/apis/admin/*` JSON | **Chosen** |
| C. Django admin with custom templates | Server-rendered admin | Partial — keep for model-level rescue, not the product surface |

Decision: **B**, with A kept as the editorial backend and C kept as break-glass. The
admin app is a route group in the existing Astro app (same repo, same build), guarded by
a server-checked staff role; the browser never decides access.

### 7.2 FlyonUI integration (Tailwind v4, Astro 5)

FlyonUI **v2.5.0** is current, MIT, CSS-first, and supports Tailwind v4. Install inside
`platform/frontend`:

```bash
npm i -D flyonui@latest
```

`src/styles/admin.css` (imported only by the admin layout, so the public bundle is untouched):

```css
@import "tailwindcss";
@plugin "flyonui";
@import "../node_modules/flyonui/variants.css";
@source "../node_modules/flyonui/dist/index.js";
```

JS behaviour (dropdowns, modals, tabs, datatables) is a single import in the admin
layout's client script:

```js
import "flyonui/flyonui.js";
```

Verification gates for the integration:

1. `astro check` clean.
2. Public pages contain **zero** FlyonUI class names (`grep -r 'btn-primary\\|card-body'` on
   the built public HTML, ignoring the admin route).
3. Admin route dark mode follows the site's `.dark` class on `<html>`, not OS preference.
4. Contrast: primary button on both themes ≥ 4.5:1 (the platform port already had one
   dark-mode contrast defect; do not repeat it).

### 7.3 Token bridge

FlyonUI themes are CSS variables. The bridge maps Lexend values onto them **once**, in
`admin.css`, so a theme change stays a one-file edit:

```css
/* Shape only — confirm exact variable names against node_modules/flyonui/theme.css
   at implementation time; the mapping intent is what matters. */
[data-theme="operit"], :root {
  --color-primary: hsl(166 66% 35%);        /* #1E9579 */
  --color-primary-content: hsl(0 0% 100%);
  --color-secondary: hsl(26 50% 95%);       /* #F5EEE9 */
  --color-accent: hsl(80 100% 80%);         /* #DDFF9A */
  --color-base-100: hsl(40 25% 99%);
  --color-base-content: hsl(0 0% 27%);
  --radius-box: 4px;
  --radius-field: 4px;
  --radius-selector: 4px;
}
```

The admin uses **semantic** FlyonUI classes (`btn`, `card`, `table`, `tabs`) with the
Lexend variables; it does not import the marketing components, so the two surfaces can
evolve separately without forking tokens.

### 7.4 Admin information architecture

| Route | Purpose | Key components | API |
|---|---|---|---|
| `/admin-app/` | Dashboard: MRR, trials ending, failing jobs, device health | `StatCard`, `DataTable`, `Alert` | `GET /apis/admin/overview/` |
| `/admin-app/subscriptions/` | Plans, subscriptions, seats, trials, dunning | `DataTable`, `Drawer` filters, `Tabs` | `/apis/admin/subscriptions/` |
| `/admin-app/tenants/` | Tenant + branch CRUD | `DataTable`, form primitives | `/apis/admin/tenants/` |
| `/admin-app/devices/` | POS terminals and kiosk fleet, last heartbeat, firmware | `DataTable`, `StatusDot` | `/apis/admin/devices/` |
| `/admin-app/crm/` | Pipelines, stages, deal cards | `Tabs`, `Card`, `Dropdown` | `/apis/admin/crm/` |
| `/admin-app/integrations/` | Connector catalogue, connections, health | `IntegrationGrid` | `/apis/admin/integrations/` |
| `/admin-app/workflows/` | Trigger/action rules and run log | `WorkflowSteps`, `DataTable` | `/apis/admin/workflows/` |
| `/admin-app/canvas/` | Visual workflow designer | `CanvasSurface` + palette/inspector | `/apis/admin/canvases/` |
| `/admin-app/audit/` | Immutable event log, filter by actor/entity | `DataTable` | `/apis/admin/audit/` |
| `/admin-app/settings/` | Brand, locales, feature flags, secrets **names** only | form primitives | `/apis/admin/settings/` |

Access rules (server-enforced, tested in the testing plan):

- `is_staff` **and** tenant membership **and** a role from the shared permission checker.
- Mutations require same-origin + CSRF; the Astro proxy forwards the session cookie.
- Personalized admin responses are `Cache-Control: private, no-store`.
- Secrets are never rendered; only names and last-rotated timestamps.

---

### 7.5 Workspace boundary — the FlyonUI admin is platform-only (confirmed 2026-11-23)

The FlyonUI admin **workspace** ships in `Clients/platform` and nowhere else.
`custom-platform` keeps Wagtail `/admin/` and Django `/django-admin/` and gains **no**
`/admin-app/` route group, **no** FlyonUI dependency and **no** subscription models.
This is the confirmation of the open question left in the previous pass.

| Concern | `Clients/platform` | `Clients/custom-platform` |
|---|---|---|
| `/admin-app/*` route group | yes (§7.4) | **no** |
| `flyonui` package | dev dependency, admin layout only | **must stay absent** |
| Subscription / device / workflow / canvas models | yes (§8, §9, §10) | no |
| Editorial admin | Wagtail `/admin/` | Wagtail `/admin/` (its only admin) |
| Relational break-glass | Django `/django-admin/` | Django `/django-admin/` |
| Admin test suite | `admin-access.spec.ts` + `tests_admin.py` | ADM matrix only (testing plan §3.1) |
| Restyle waves (theme plan) | W0–W8 | W0–W5 only |

Guard rails — the boundary is tested, not documented-only:

1. `platform/frontend/package.json` is the only manifest allowed to contain
   `flyonui`. A workspace check fails when `custom-platform/frontend/package.json`,
   `package-lock.json` or `bun.lock` mentions it (testing plan PLT-10).
2. `flyonui` is imported by `src/styles/admin.css` and the admin layout's client script
   only. `globals.css` never imports it, so the public bundle cannot gain FlyonUI classes;
   the built public HTML is grepped for `btn-`, `card-body`, `modal-box` and must be empty
   outside the `/admin-app/` tree.
3. `custom-platform/backend` grows no `apps/subscriptions/`. If a sharing need appears, the
   models move into a shared package with its own register entry — never a silent second copy.

Why platform-only: FlyonUI is a second component vocabulary. One product owning it keeps
its token bridge (§7.3) a one-file edit and keeps the marketing site's "zero FlyonUI"
guarantee meaningful.

### 7.6 The subscriptions workspace (screens)

`/admin-app/subscriptions/` is a workspace, not a single table: six panes behind one shell,
reached by `Tabs` and deep-linkable (`?pane=trials`).

| Pane | Columns / actions | API | Filters |
|---|---|---|---|
| Plans | code, name, price monthly/annual, seats, devices, active version | `GET/POST /apis/admin/plans/` | family (POS / CRM / KIOSK), archived |
| Subscriptions | tenant, plan, status, period end, MRR, owner | `GET /apis/admin/subscriptions/` | status, plan, trial-ending-7d |
| Seats | subscription, seat holder, device/user, assigned/released dates | `GET/POST /apis/admin/seats/` | over-allocated only |
| Trials | tenant, plan, days left, activation progress, owner | `GET /apis/admin/trials/` | ending today / 7d / 30d |
| Dunning | invoice, attempt count, next retry, last error | `GET /apis/admin/dunning/`, `POST …/retry/` | provider, attempt ≤ 5 |
| Invoices | number, tenant, amount, currency, status, provider ref | `GET /apis/admin/invoices/` | period, status |

Components: `DataTable` (density, sticky header, row actions), `Drawer` filters, `Tabs`,
`StatusDot` for state, `StatCard` header strip (MRR, trials ending, past-due amount,
churn this period), `Alert` for the dunning banner, `EmptyState` per pane. FlyonUI supplies
the table/tabs/modal behaviour through the §7.3 bridge; state colours come from `--fu-*`,
never from FlyonUI's default palette.

Mutating panes (plan version, retry charge, seat reassignment, cancel) require the `staff`
role **and** tenant membership, are same-origin + CSRF checked, and write an audit row. The
support role sees every pane and mutates none (ADM-06, UC-5).

## 8. Subscription and entitlement domain (backend)

| Entity | Fields that matter | Notes |
|---|---|---|
| `Plan` | `code` (`pos`/`crm`/`pos_crm`/`kiosk`), `product` (`pos`/`crm`/`both`/`addon`), `edition` (`standard`/`pro`/`addon`), `name`, `monthly_price`, `annual_price`, `seat_included`, `features[]` | Seeded; price changes are versioned, never edited in place |
| `Subscription` | `tenant`, `plan`, `status`, `trial_ends_at`, `current_period_start/end`, `cancel_at` | One active subscription per tenant per plan family |
| `Seat` | `subscription`, `user_or_device`, `assigned_at` | Seats are reassignable; usage is metered per period |
| `Entitlement` | `subscription`, `key`, `limit`, `used` | What the product actually checks; never read `Plan` directly at runtime |
| `Invoice` / `Payment` | `subscription`, `amount`, `currency`, `status`, `provider_ref` | Provider-agnostic; webhook-driven |
| `SubscriptionEvent` | `subscription`, `kind`, `payload`, `actor` | Audit trail for state transitions |

State machine:

```
trialing ──pay──▶ active ──cancel──▶ canceling ──period end──▶ canceled
    │                │  ▲
    │ trial ends     │  └── reactivate
    ▼                ▼
 past_due ◀──payment fails── active
    │
    └──dunning exhausted──▶ suspended ──pay──▶ active
```

Rules:

- Entitlement checks are **server-side** and cached per tenant; the admin UI never
  decides what a tenant may use.
- Trial → active uses the same code path as renewal (one transition function, tested).
- Suspension is reversible and never deletes data.
- Every transition writes `SubscriptionEvent` in the same transaction.

### 8.1 Plan catalogue — editions, names and product relation

Four billing codes, three customer-facing editions. The catalogue is the single source for
`code`, `edition`, `product`, name and price; `/pricing/`, the purchase journey and the
entitlement writer read it, and nothing else defines a plan.

| Code | Edition | Customer name | Product | Monthly | Annual | Seats | Devices | Entitlement keys |
|---|---|---|---|---|---|---|---|---|
| `pos` | `standard` | Operit Standard — POS | POS | 49 | 490 | 3 | 2 terminals | `pos.catalog`, `pos.checkout`, `pos.shifts`, `pos.offline` |
| `crm` | `standard` | Operit Standard — CRM | CRM | 39 | 390 | 5 | 0 | `crm.contacts`, `crm.pipeline`, `crm.tasks` |
| `pos_crm` | `pro` | Operit Pro — POS + CRM | POS + CRM | 79 | 790 | 8 | 2 terminals | union of both + `crm.shared_customer_record` |
| `kiosk` | `addon` | Operit KIOSK | POS add-on | 29 | 290 | 0 | 1 kiosk | `kiosk.ordering`, `kiosk.catalog_sync` |

**Related names.** These are the only words the site and the app use for a plan. A `code`
is a billing key and is never shown to a customer.

| Name | Resolves to | What it means |
|---|---|---|
| **Trial** | `trialing` status on `pos` or `crm` | 14 days, no card, entitlements active immediately. A subscription **status**, not a price row, so converting a trial changes no plan |
| **Standard** | `pos` or `crm` | Base edition of exactly one product. A Standard tenant gets no surface from the other product |
| **Pro** | `pos_crm` | Both products. Pro is defined by product coverage, not by a feature gate on one product — it is the only edition with `crm.shared_customer_record` |
| **KIOSK** | `kiosk` | Add-on unit for a Standard (POS) or Pro tenant; refused without one |

Rules:

- **Codes are stable; editions are new.** `pos`, `crm`, `pos_crm` and `kiosk` keep their
  values because the `/pricing/#package-pos`, `#package-crm` and `#package-pos-crm` anchors
  and the PUR/SUB tests already use them. Renaming an edition is a catalogue edit; renaming
  a code is a data migration with no customer benefit.
- **No `pos_pro` / `crm_pro` yet.** A Pro that covered one product would mean a second
  feature ladder per product. If POS-only pro capabilities arrive, they get `pos_pro` and
  this table grows; until then Pro means both surfaces.
- **Trial is one per tenant per product.** A tenant may trial POS, then CRM; not POS twice.
  This narrows PUR-04's "one trial per tenant per plan family" to the product.
- **Prices are unchanged.** Trial 0, Standard 49 (POS) / 39 (CRM), Pro 79, KIOSK 29; annual
  remains ten months. A price change creates a `PlanVersion`, never an edit in place.
- The `Plan` row carries `product` (`pos`/`crm`/`both`/`addon`) and `edition`
  (`standard`/`pro`/`addon`) so the site can label a plan without parsing its name and the
  app can tell which product a subscription unlocks.

`kiosk` requires an active `pos` or `pos_crm` (server rule, not UI-only). Annual is billed
as ten months. `Entitlement` rows are materialised at activation from the plan version, so
runtime checks never read `Plan`.

**Measured against the repo (2026-11-23).** The channel is not speculative — the runtime
already exists and only the commercial wrapper is missing:

| Evidence | Path | What it proves |
|---|---|---|
| `KioskSession`, `KioskCartItem` (`pos_full` tables `full_kiosk_sessions`, `full_kiosk_cart_items`) | `POS/cloud-server/backend/apps/pro/models/kiosk.py` | One kiosk = one session-bearing device, with its own label, payment method and closed state |
| `catalog()`, `start_session()`, `add_item()`, `cart_summary()`, `checkout()` | `apps/pro/services/kiosk.py` | Catalog sync and ordering are real behaviours, and kiosk checkout reuses the canonical `sale_checkout` (no second sale path) |
| `kiosk_catalog.html`, `kiosk_stats.html`, `/kiosk*` routes | `apps/pro/templates/fusion/`, `views_urls.py` | The touchscreen surface and its stats tile already have server-rendered views |
| "Kiosk shell" row, L1 **device** surface | `POS/plans/19-three-edition-product-matrix.md` §3 | It is graded as device capability, matching this plan's device-scoped add-on and one-kiosk limit |

Two consequences for the ladder: `kiosk.catalog_sync` maps to the existing `catalog()`
feed and `kiosk.ordering` to `add_item` → `checkout`; and the entitlement is **per kiosk
unit** (two kiosks = quantity 2), because the limit is enforced against device records,
not seats.

**Name collision to keep out of the code.** `kiosk` is also a *branch type* in
`POS/main/configs/backend/branches.yml` (a venue, e.g. "Marina Kiosk", `KSK`). The plan
code `kiosk` is the self-service add-on; entitlement code must never be inferred from
`branch_type`, or every retail booth would silently receive kiosk ordering.

### 8.2 The purchase and provisioning process (end to end)

Every stage names the surface, the server rule and the test that proves it. IDs `PUR-nn`
are asserted in `subscription-lifecycle.spec.ts` and `backend/apps/*/tests_subscriptions.py`.

| # | Stage | Surface | Server rule | Test |
|---|---|---|---|---|
| PUR-01 | Discover plans | `/pricing/` — `PricingMatrix`, monthly/annual `Tabs`, comparison `DataTable` | prices read from the active `PlanVersion` only | PLT-01 |
| PUR-02 | Plan detail | `/pricing/[plan]/` — hero, feature list, limits table, FAQ `Accordion` | unknown code → 404, archived plan → 410 | PLT-01 |
| PUR-03 | Start | `/subscribe/[plan]/` — account or sign-in, tenant name, country, seat estimate | seat estimate re-validated on POST; email uniqueness enforced server-side | PUR-03 |
| PUR-04 | Trial | same page, `trialing` created without a card (flag `BILLING_TRIAL_NO_CARD`) | 14 days, one trial per tenant **per product** (POS or CRM); entitlements active immediately | SUB-01 |
| PUR-05 | Checkout | provider-hosted page; `CheckoutSession` row written **before** the redirect, keyed `tenant+plan+attempt` | no card data in our DB; a session is reusable only by its tenant | PUR-05 |
| PUR-06 | Return | `/subscribe/success/?session=…` | session verified with the provider server-side, then the single transition from `trialing` or `past_due` to `active` | PUR-06 |
| PUR-07 | Failure | `/subscribe/failed/?session=…` | trial state preserved; retry returns to PUR-05 | PUR-07 |
| PUR-08 | Provision | post-activation hook (same transaction) | default branch (POS), default pipeline (CRM), owner seat, welcome email, in-app checklist | SUB-01 |
| PUR-09 | Seats & devices | `/profile/subscription/`, `/admin-app/subscriptions/?pane=seats` | seat N+1 and device N+1 rejected 409 with the limit named | SUB-05 |
| PUR-10 | Gating | product surfaces | `tenant.can(key)` + `tenant.limit(key)`; `past_due` → banner + grace, `suspended` → read-only | SUB-06 |
| PUR-11 | Renewal & dunning | provider webhook → `/apis/billing/webhook/` | idempotent by provider event id; retries D+1/D+3/D+7 then `suspended`; recovery → `active` without data loss | SUB-02, SUB-03 |
| PUR-12 | Change / cancel | `/profile/subscription/` plan actions | upgrade prorated; downgrade at period end with seat reconciliation; cancel → `canceling` → `canceled`; illegal transitions raise | SUB-02, SUB-04, SUB-07 |

Offboarding (no PUR id, tested with SUB-02): CSV export, seats and devices released, data
retained 30 days, deletion only on explicit request.

Provider boundary: `billing/provider.py` defines `create_checkout`, `verify_session`,
`parse_webhook`, `refund`. Development uses a fake provider that signs its own webhooks;
no provider SDK leaks into views, so the state machine is testable without network access.

### 8.3 Website surfaces and their theme design

These pages are the product's front door and must look like the theme, not like a second
design language. Each row names the Astro component set from §5 plus the Django partial
that renders the same surface on the Fusion road (both roads, per the project contract).

| Surface | Composition | Theme primitives used | Django partial |
|---|---|---|---|
| `/pricing/` | hero (`display-5`), billing `Tabs`, four edition `Card`s — Standard POS, Standard CRM, Pro (POS + CRM) and KIOSK — with `Badge` "Most popular" on Pro and `Badge` "14-day trial" on both Standard cards, comparison `DataTable`, `Alert` annual saving, FAQ `Accordion`, closing CTA | card, tab, table, badge, alert, accordion, button, section | `apps/content/templates/blocks/pricing_*.html` |
| `/pricing/[plan]/` | sticky order summary `Card`, feature list, limits table, `Field` currency selector, trust row | card, table, form, button, list | `blocks/plan_detail.html` |
| `/subscribe/[plan]/` | two-column form (`Progress` steps), order summary, `Field` inputs, `Modal` terms | form, progress, modal, button, card | `blocks/subscribe_form.html` |
| `/subscribe/success/` | receipt `Card`, next-step checklist, `Alert` success | card, alert, list | `blocks/subscribe_result.html` |
| `/subscribe/failed/` | `Alert` danger, retry CTA, support link | alert, button | `blocks/subscribe_result.html` |
| `/profile/subscription/` | plan `Card`, usage `StatCard`s, invoice `DataTable`, `Dropdown` plan actions, `Modal` cancel confirm | card, table, stat, dropdown, modal | `apps/domain/site/templates/profile/*` |
| `/download/` | one `Card` per owned package, `Badge` with the plan, `Button` per **published** artefact, `DataTable` of version/size/sha256, `Alert` empty state, trial `Card` | card, badge, button, table, alert, accordion | `blocks/download_*.html` |
| `/download/<app>/` | platform `Tabs`, changelog list, requirements `Accordion`, trust row (`Signed` · `SHA-256` · `Offline-first`) | tab, accordion, badge, list | `blocks/download_detail.html` |
| `/download/thanks/` | three-step strip (download → install → enter code), `Progress`, `Alert` success | progress, alert, list | `blocks/download_result.html` |
| `/link/` | 6-character code `Field`, package/branch summary `Card`, `Alert` warning for a device-limit refusal | form, card, alert | `blocks/app_link.html` |

Design rules taken from the theme source
(`assets/theme/src/assets/scss/theme/common/config.scss`): radius **4 px** on cards and
fields (buttons 0), primary **#1E9579**, secondary cream **#F5EEE9**, tertiary lime
**#DDFF9A** for the highlight only (one per page), gray **#45454C** body text, heading
weight 700 at `-4` letter-spacing, body 400. Prices use tabular figures and keep the
currency attached to the amount (`49 €/mo`, `490 €/yr`); the annual saving is stated in
money, not percent. Every page has one `h1`, and RTL is the same page with logical
properties — no mirrored stylesheet.

### 8.4 Entitlement matrix

| Capability | Standard · POS (`pos`) | Standard · CRM (`crm`) | Pro · POS + CRM (`pos_crm`) | KIOSK add-on (`kiosk`) |
|---|---|---|---|---|
| Catalog & checkout | ✓ | — | ✓ | — |
| Shifts, receipts, offline queue | ✓ | — | ✓ | — |
| Contacts, pipeline, tasks | — | ✓ | ✓ | — |
| Shared customer record | — | — | ✓ | — |
| Terminal seats | 2 | 0 | 2 | — |
| Kiosk enrolment | — | — | — | 1 |
| User seats | 3 | 5 | 8 | 0 |

Trial carries the entitlement set of the product it trials (`pos` or `crm`); it never
carries Pro's shared customer record.

A suspended tenant keeps read-only access to its own data for 30 days; a canceled tenant
keeps export only. Gating is a server decision surfaced by the UI, never the reverse.

### 8.5 Acceptance for the subscription programme

1. A visitor can start a Trial and buy Standard (POS or CRM), Pro (POS + CRM) or the KIOSK
   add-on (rule enforced) end to end on the public site, priced in EUR, monthly or annual,
   in LTR and RTL — and every surface names the edition, never the code.
2. Every stage in §8.2 has one integration test and one browser test; no stage is
   "visually verified only".
3. No card data, provider secret or customer PII reaches an admin workspace response body.
4. Seat/device over-allocation is impossible through the UI **and** the API.
5. Dunning recovery restores entitlements without re-provisioning or data loss.
6. The FlyonUI admin exists only in `Clients/platform` (§7.5 guard rails green).
7. A paid package leads to a signed, tenant-scoped installer and a working in-app plan
   check, including the KIOSK add-on (see §8.6).

### 8.6 App delivery, downloads and KIOSK

The subscription domain above stops at entitlement. What the customer actually installs,
how the app verifies the plan without a network, and where the installer comes from are
designed in [`apps-packages-cloud-delivery.md`](apps-packages-cloud-delivery.md). This
section records only the boundaries this plan owns:

| Boundary | Rule |
|---|---|
| Package vs app | `pos`/`crm`/`pos_crm`/`kiosk` are billing objects; `operit-pos`/`operit-crm`/`operit-kiosk` are artefacts. `pos_crm` ships two apps, not a third binary |
| Plan check | The app verifies an Ed25519 **entitlement snapshot** (`keys`, `limits`, `status`, `grace_until`); it never reads `Plan`, prices or `PlanVersion` |
| Offline | 14-day grace, then read-only — never a hard lock and never blocked sale writes (delivery plan §5.4) |
| KIOSK | Add-on activation is refused server-side without an active `pos`/`pos_crm`; the kiosk snapshot carries no `pos.checkout` key |
| Downloads | `/download/*` renders from **published artefacts** with sha256 + signature and 5-minute tenant-scoped signed URLs; no dead platform buttons |
| Admin | Releases / Installations / Downloads / Enrolments panes join §7.6, so they are platform-only under §7.5 |
| Existing local licence | `POS/main/docs/licensing.md` (HMAC `OPOS1` tokens) survives as the `local` mode; cloud installs use the snapshot (delivery plan §5.5) |

Acceptance for this boundary is DLV-01…DLV-14 in the delivery plan; the download surface
needs this plan's P3a primitives (`Card`, `Tabs`, `DataTable`, `Alert`), so it lands after
the first component wave.

---

## 9. Integrations and workflow engine

Connector registry (backend `apps/integrations/`):

```python
CONNECTORS = {
    "pos.orders":    Connector(kind="source", events=["order.created", "order.refunded"]),
    "crm.contacts":  Connector(kind="target", actions=["upsert_contact"]),
    "kiosk.session": Connector(kind="source", events=["session.started", "session.abandoned"]),
    "webhook":       Connector(kind="both",   events=["*"], actions=["post"]),
}
```

Workflow document (the same JSON the canvas edits):

```json
{
  "version": 1,
  "name": "Refund → CRM note",
  "trigger": { "connector": "pos.orders", "event": "order.refunded" },
  "steps": [
    { "id": "n1", "type": "filter", "when": "payload.amount > 0" },
    { "id": "n2", "type": "action", "connector": "crm.contacts",
      "action": "upsert_contact", "with": { "email": "{{trigger.customer.email}}" } },
    { "id": "n3", "type": "notify", "channel": "email", "template": "refund-note" }
  ],
  "edges": [["n1", "n2"], ["n2", "n3"]]
}
```

Execution contract:

- Runs go through the existing django-fusion task registry; each step is idempotent
  (keyed by `run_id + step_id`).
- Retries: exponential, max 5, then dead-letter with the failing payload.
- Every run stores `RunLog{status, step, duration, error}` — the admin reads that table.
- Secrets are referenced by **name**, resolved server-side; never stored in the canvas JSON.
- Validation is a pure function shared by the editor (client hints) and the server
  (authoritative); the editor cannot save a graph the server rejects.

---

## 10. Canvas designer

| Concern | Decision |
|---|---|
| Data model | Nodes `{id, type, x, y, config}`, edges `{id, from, to, condition}`, `viewport`, `version` |
| Persistence | `Canvas` + `CanvasRevision` rows; every save appends a revision (undo = restore) |
| Rendering | SVG edges + absolutely-positioned DOM nodes (not `<canvas>`) so nodes stay accessible and testable |
| Interaction | Drag, marquee, snap-to-grid, zoom 25–200 %, keyboard pan, `Cmd/Ctrl+Z` |
| Accessibility | Node list view as an equivalent editor surface; every node reachable by keyboard; focus ring visible |
| Performance budget | 200 nodes / 400 edges at 60 fps; degrade with virtualised off-screen nodes beyond that |
| Tests | Graph round-trip (JSON → render → JSON), validation rejects cycles/orphans, Playwright drag + save + reload |

---

## 11. Use cases

| ID | Actor | Flow | Acceptance |
|---|---|---|---|
| UC-1 | Retail chain owner | Buys POS + KIOSK ×2 (one add-on unit per kiosk), adds two branches, assigns 6 POS seats and enrols 2 kiosk devices | Entitlements enforce 6 seats / 2 terminals / 2 kiosks; over-assignment blocked server-side; a `kiosk`-**branch type** with no add-on gets no kiosk rights |
| UC-2 | CRM-only team | Subscribes to CRM, invites 3 seats, cancels at period end | Status `canceling` → `canceled`; data retained; no POS surfaces appear |
| UC-3 | Ops admin | Creates "refund → CRM note" in the canvas, enables it | First matching event creates exactly one CRM note; run log shows 3 steps |
| UC-4 | Finance admin | Card fails → dunning → suspension → payment → reactivate | Each transition appears in audit; entitlements flap with status |
| UC-5 | Support agent | Opens tenant detail, sees device heartbeat and integration errors | Read-only access for support role; mutations forbidden (403 tested) |

---

## 12. Phases

| Phase | Deliverable | Exit criteria |
|---|---|---|
| **P0 · Foundation** | `lib/variants.ts`; tokenise the 63 hard-coded colours; P0 primitives (§5); component audit spreadsheet checked in as a doc | `astro check` clean; zero `#hex` in `components/`; `component-structure-check` passes |
| **P1 · Profile** | Five tabs, deep links, shared primitives, signed-out states | Each tab has a Playwright spec; two-account isolation proven |
| **P2 · Admin shell** | `/admin-app/` route group, FlyonUI installed and scoped, `DashboardShell`, auth guard | Public bundle has no FlyonUI classes; staff-only guard tested (anonymous 401, non-staff 403) |
| **P3a · Subscription website** | `/pricing/`, `/pricing/[plan]/`, `/subscribe/[plan]/`, success/failed on **both roads** (§8.3) | PUR-01…PUR-07 green in Playwright and Django tests; RTL render checked |
| **P3b · Subscription backend** | Domain models, state machine, entitlements, webhook, `/apis/admin/subscriptions/` + §7.6 workspace | SUB-01…SUB-07 green; provider fake signs webhooks; seat limits enforced server-side |
| **P4 · Integrations** | Connector registry, connections UI, run log | One real connector round-trip; failure path dead-letters |
| **P5 · Canvas** | Designer, revisions, validation | Round-trip and drag tests green; server rejects invalid graphs |
| **P6 · Hardening** | A11y (focus, contrast, keyboard), RTL pass, performance budget, docs | Contrast ≥ 4.5:1; admin usable at 360 px; budget met |

Each phase lands with its own tests; no phase closes on "it renders".

---

## 13. Verification commands

```bash
cd Clients/platform/frontend
npm run check                       # astro check
npm run build                       # requires backend for SSG fetches
python3 -m http.server 4321 --directory dist     # visual gate

cd ../backend
python manage.py check
python manage.py test apps.pages apps.learning   # extend with the new admin tests
```

Gate that must be added with P0:

```bash
# fails when a component reintroduces a raw colour
! grep -rnoE '#[0-9a-fA-F]{3,6}' frontend/src/components
```

---

## 14. Skills

### Use (already local)

| Skill | When |
|---|---|
| `.agents/skills/platform-theme-audit` | After any token/font/component change — audits the clone against `assets/theme` |
| `.agents/skills/component-structure-check` | Before/after adding or moving a component — fails layer inversions |
| `.agents/skills/design-system-tokens` | Defining the token/variant layer and its test cases |
| `.agents/skills/playwright-best-practices` | Writing the admin/profile browser specs |
| `.agents/skills/website-screenshot` | Visual review of the admin at three widths |
| `.agents/skills/use-case-triage` | Turning the §11 use cases into ranked tickets |

### Registry candidates (`bunx skills find`, 2026-11-23)

| Skill | Installs | Verdict |
|---|---|---|
| `currents-dev/playwright-best-practices-skill@playwright-best-practices` | ~110K | Recommend — same skill already vendored locally; install to keep it updated |
| `anthropics/knowledge-work-plugins@design-system` | ~4.8K | Optional — general design-system guidance |
| `owl-listener/designer-skills@theming-system` | ~2.6K | Optional — theming workflow |
| `peixotorms/odinlayer-skills@flyonui` | ~9 | **Do not** rely on it — too few installs; use the official FlyonUI docs |

### Skills to create after P0

| New skill | Contents |
|---|---|
| `platform-variant-audit` | Parse every `ui/*.astro` prop interface, report components missing `variant/tone/size`, and fail on raw hex |
| `flyonui-admin-guard` | Verify FlyonUI stays inside `/admin-app`, token bridge intact, dark mode follows `.dark` |
| `subscription-state-machine` | Given a transition table, generate the model + tests and assert no illegal transition |
| `canvas-graph-roundtrip` | Validate node/edge JSON both directions and reject cycles/orphans |

---

## 15. Fixes and risks found in this analysis

1. **63 raw hex values** across `frontend/src/pages` and four component files — the exact
   class of drift the theme-audit skill exists to catch. Tokenise in P0 and gate it in CI.
2. **Two divergent component trees.** `platform` and `custom-platform` share names but not
   implementations; variant work here must not be copy-pasted back without an explicit
   master-plan entry. Add a `component-drift` report (name, props, hex count) rather than a
   shared package.
3. **Profile is one Alpine monolith.** Tabs, billing and integrations cannot be tested or
   cached independently until it is split; P1 does that before adding features.
4. **No admin surface exists in the frontend** while Wagtail admin carries editorial only.
   Until P2, subscription/device/integration work has nowhere to live.
5. **Playwright version skew.** `platform` declares `@playwright/test ^1.62.0` while
   `custom-platform` pins `1.49.1` with a symlink workaround. Pin both to one version before
   the admin specs land, or CI will run two different runners.
6. **FlyonUI adoption risk.** It is a second component vocabulary. Mitigation: semantic
   classes only inside `/admin-app`, token bridge in one file, and the "zero FlyonUI classes
   in the public bundle" gate. Scope is now decided (§7.5): platform only.
7. **The purchase journey had no plan.** §8.1–§8.5 add the plan ladder, the thirteen-stage
   process, the page designs and the entitlement matrix — previously the plan stopped at
   the data model, which is why no PUR test existed.
8. **Price editing risk.** Editing `Plan` in place would silently change what existing
   tenants pay. §8.1 makes plan versions immutable and the admin editor creates versions.

---

## 16. Restyle handoff

The visual rebuild this plan depends on — adopting `platform/assets/theme` across the
Astro frontend **and** the Django/Wagtail templates of both projects — lives in
[`theme-restyle-frontend-backend.md`](theme-restyle-frontend-backend.md). Its W0–W1 waves
(token contract + primitives) are the same work as P0 here; do not run them twice.

The admin workspace is **out of scope** for that plan's public-site waves: it consumes the
bridge in §7.3 and keeps FlyonUI semantics. Cross-reference: that plan §7 marks
`/admin-app/*` as "theme tokens, FlyonUI classes"; this plan's §7.5 is the authority on
the boundary.
