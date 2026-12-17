# Kanakku Theme Clone — `assets/theme/operit-kanakku/`

This directory is a **component-organized clone** of the Kanakku admin template
(`https://kanakku.dreamstechnologies.com/html/`), adapted so the Operit POS
project can reuse its page patterns, Bootstrap asset structure, and static
organization without copying a monolithic template as one big blob.

It is **not** a finished product. It is a clone skeleton plus the concrete
integration blueprint for weaving it into the existing Operit POS + django-fusion
frontend stack.

## What was analyzed

### 1. Kanakku demo page (live HTML)

The demo page at `https://kanakku.dreamstechnologies.com/html/` is a full admin
dashboard with a very broad menu tree. The visible surface includes:

- **Top chrome**: notifications bell, language switcher (`English / German /
  French / Arabic`), user menu (`Profile Settings / Reports / Notifications /
  Sign Out`), sign-out flow, profile/settings/lock-screen/auth pages.
- **Side navigation**: very deep hierarchy covering Sales & Invoicing, Inventory
  & Purchases, Finance & Accounts, Manage / Operations, Administration, Reports,
  Settings, CMS / Content, Authentication, UI Interface, Charts, Icons, Help.
- **Dashboard widgets**: Total Revenue, Revenue Target, Invoice Overview,
  Revenue & Expenses, Weekly Sales, Top 3 Products, Payment Method Distribution,
  Cash Flow, Profit Margin, Expense Breakdown, Top Customers, Recent Activity,
  Quick Actions, Recent Invoices table.
- **Data patterns**: invoice list table, status badges, export actions (PDF /
  Excel), create-new actions, detail pages (`Create Invoice / Invoice Details /
  Invoice Templates / Recurring Invoices / Delivery Challans / Credit Notes`),
  and a huge set of UI component showcase pages (tables, forms, modals,
  charts, icons, etc.).

So the useful part to clone is **not** every UI showcase page. The useful part
is the **admin shell + dashboard + data-list/detail patterns + auth/settings
shell + chart/table/modal component patterns** that map onto Operit POS's existing
pages.

### 2. django-fusion package and webpack system

django-fusion in this workspace is a **Django/Wagtail component + asset
framework**. The parts relevant to this task are:

- **`libs/django-fusion/webpack/`** — shared webpack foundation:
  - `base.config.js` — per-project webpack factory. It auto-detects a project's
    `assets/static/styles/main.scss` and `assets/static/js/app.js`, resolves
    aliases (`@shared`, `@assets`, plus project aliases), emits content-hashed
    bundles, runs MiniCssExtract + BundleTracker, copies `assets/static/libs`,
    splits vendor/common chunks, and expected output is `assets/bundles/<name>/`
    served under `/static/bundles/<name>/`.
  - `common.config.js` — shared loaders: babel for JS/JSX, sass-loader +
    postcss + autoprefixer for SCSS, asset handlers for images/fonts, vue-loader
    support, MiniCssExtract plugin.
  - `paths.js` — shared path resolver and monorepo shared-asset references.
  - `main.config.js` — **deprecated** legacy multi-site dispatcher. The current
    guidance is to use per-project configs that extend `base.config.js`.
- **`libs/django-fusion/pyproject.toml`** — in this monorepo django-fusion is
  an editable local lib pinned at `1.0.3`, not a published package install.
- **`libs/django-fusion/assets/theme/`** — shared theme library with
  tokenized SCSS, BEM components, and HTML reference templates. It contains a
  `pos/` theme tree already, which is the closest existing asset surface to what
  Operit POS wants. It is **not** Bootstrap; it is a custom fusion token/component
  system.

So django-fusion's webpack system is **real, usable, and project-scoped**. It
can absolutely be used to bundle Bootstrap CSS + JS and custom theme JS for a
cloned admin shell. What is missing in the local tree is any project-owned
webpack config for Operit POS that points at the cloned static assets.

### 3. Current Operit POS frontend architecture

The Operit POS desktop frontend is **Astro + React islands**, not a classic
server-rendered Django template app.

- `package.json` — Astro 5 + React 19 + Tauri 2. FlyonUI is already in
  dependencies, plus Tailwind 4 toolchain. There is **no Bootstrap dependency**
  today.
- `src/layouts/Layout.astro` — global chrome: inline theme/language bootstrap,
  splash screen, then `<AppIsland client:only="react" />`.
- `src/AppIsland.tsx` — React provider tree: ThemeProvider, LanguageProvider,
  AuthProvider, CurrencyProvider, ModalProvider, AppShell.
- `src/components/AppShell.tsx` — route-driven React island. Pages are lazy
  loaded by route (`/dashboard`, `/sale`, `/settings`, `/products`, etc.). Auth
  guard, offline banner, global chat widget, scroll-to-top.
- `src/pages/*.astro` — thin Astro pages that mostly just set the title and hand
  off to `Layout`.
- `src/components/ui/` — compiled UI primitives (Button, Modal, DataTable,
  StatCard, SearchInput, DatePicker, FormModal, ConfirmDialog, tooltip, badge,
  avatar, tabs, Card, Skeleton, StatusToast, etc.).
- `src-tauri/src/` — Rust/Tauri backend: db models, auth, roles, permissions,
  hardware/thermal printer, sales, kitchen tickets, customers, suppliers,
  payroll, finance, settings, email, sync queue.

Important consequence: **Operit POS already has a modern component surface
(FlyonUI + Tailwind + custom UI primitives)**. Adding a Bootstrap clone does
not mean replacing that. It means introducing a **second, parallel asset source**
for the pages/admin shell that should reuse Kanakku's layout and widget
patterns, while still fitting into the Astro/React island entry points and the
django-fusion webpack pipeline for the static bundle side.

## Clone created

Created:

- `assets/theme/operit-kanakku/` (product-scoped variation dir, moved here
  from `POS/operit-dev/theme/kanakku/`)
  - `html/` — Kanakku-style HTML page templates (admin shell, dashboard,
    data-list pages, detail pages, auth pages, UI showcase placeholders).
  - `assets/css/` — theme + page CSS entry points.
  - `assets/js/` — admin shell JS, dashboard widgets, table/search logic,
    notification bell, language switcher, chart wrappers.
  - `assets/img/` — logos, avatars, status icons, placeholder images.
  - `assets/fonts/` — icon font / brand font stubs.
  - `assets/plugins/` — page-specific plugin entrypoints (datatable, charts,
    print/receipt, editor).
  - `assets/vendor/` — vendored library stubs and notes (Bootstrap, chart
    libs, icon sets).

This is a **component-separated clone**: page HTML, base CSS, page JS, vendor
notes, and image/font assets are separated instead of lumping everything into a
single template folder.

## How this should be used

There are two realistic integration paths, and both should be represented:

### Path A — Django-fusion webpack + static bundle usage (today's strongest fit)

If the Kanakku clone is treated as a **static admin theme** (not the React
island app), it can be wired with django-fusion's webpack pipeline:

1. Add a project-owned webpack config under
   `POS/operit-dev/webpack/kanakku.config.js` extending
   `libs/django-fusion/webpack/base.config.js`.
2. Entrypoints:
   - `assets/static/styles/main.scss` → compiled `main.css`
   - `assets/static/js/app.js` → compiled `app.js`
   - optional page/plugin entries under `assets/js/plugins/*.js`
3. Vendor/alias handling:
   - Bootstrap CSS from npm (or a bundled copy) imported in `main.scss`.
   - Bootstrap JS + Popper from npm, bundled as part of `app.js` or a dedicated
     vendor chunk.
   - Chart library + datatable plugin + icon set as separate entries where
     useful.
4. Output:
   - `POS/operit-dev/assets/bundles/kanakku/`
   - `bundles.json` consumed by django-webpack-loader for `{% render_bundle %}`
     if the Django side is ever used for these pages.
5. Fusion CSS styles connection:
   - The clone should **not** replace `assets/theme/`.
   - Where overlap exists, the clone's SCSS should import the fusion POS theme
     tokens/components it wants to reuse, and add a Bootstrap layer on top for
     the Kanakku-specific admin look.

This path is best if the team wants a **server-rendered or static-generated
admin sibling** to the existing React island app.

### Path B — React/Astro island integration (Operit POS's current app path)

If the team wants the Kanakku clone's page patterns **inside the existing app**,
the work is different:

1. Keep the Bootstrap assets as **theme/bundle material**, not as a second full
   frontend framework.
2. Use the clone's HTML as **page layout reference** for new or revised
   `src/app/pages/*` and `src/pages/*.astro` files.
3. Reuse existing UI primitives where possible; only wrap Bootstrap widgets
   (datatable, charts, modals) when the Kanakku pattern is specifically wanted.
4. Bundle Bootstrap through django-fusion webpack **or** through the existing
   Astro/Vite asset pipeline, but not both for the same files.

## Recommended next implementation order

1. Finalize the clone folder structure and create the first concrete page set:
   admin base, dashboard, invoice/list, invoice/detail, auth/login,
   settings/appearance.
2. Create the project webpack config for the Kanakku static bundle.
3. Wire the first SCSS entry that imports Bootstrap + the fusion POS theme +
   Kanakku admin overrides.
4. Build the dashboard widget JS (revenue, invoice overview, payment
   distribution, recent activity) as reusable modules, not inline page scripts.
5. Map Kanakku pages to Operit POS equivalents and decide which pages become real
   implementations vs. placeholder showcase pages.

## Notes and caveats

- The demo page content suggests a commercial admin template with many UI
  showcase pages. Only clone what maps to Operit POS's product needs.
- Bootstrap should be treated as a **component/library layer**, layered under or
  beside FlyonUI/Tailwind, not as a wholesale replacement.
- django-fusion webpack is the right integration point for **static bundle
  builds**. It is not a runtime framework for the React island shell.
- The shared theme library at `libs/django-fusion/assets/theme/` is a
  better home for reusable tokens/components than duplicating them inside the
  clone. The clone should import from there where it makes sense.

## Directory map (current)

```text
assets/theme/operit-kanakku/
├── README.md                  # this file
├── html/
│   ├── base.html
│   ├── dashboard.html
│   ├── invoices.html
│   ├── invoice-detail.html
│   ├── login.html
│   ├── settings.html
│   └── ui/
├── assets/
│   ├── css/
│   │   ├── main.scss
│   │   ├── bootstrap-overrides.scss
│   │   └── kanakku-admin.scss
│   ├── js/
│   │   ├── app.js
│   │   ├── admin-shell.js
│   │   ├── dashboard-widgets.js
│   │   └── notifications.js
│   ├── img/
│   ├── fonts/
│   ├── plugins/
│   └── vendor/
```
