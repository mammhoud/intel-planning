# Theme Variation — Invoice/Billing Admin DNA (Operit)

> **Status:** Shipped — measured tokens, component families, responsive ladder and authored
> reference pages (2026-11-03). Operit defaults to this variation; `crm` remains selectable.
> Plan: `POS/docs/plans/operit/theme-and-responsive-ui-plan.md` (POS submodule, branch `v1`).
> **Variation id:** `theme` · **Token prefix:** `--op-theme-*` (source: `--op-theme-*` → product: `--op-*`) · **BEM prefix:** `op-theme-`
> **Activation:** `<html data-theme="theme" data-brand="operit">` — the
> `[data-theme="theme"]` remap lives in `../engine/_op-engine.scss` and the product imports
> `theme/index` from `CRM/frontend/src/styles/theme.scss`.

## Source

| Field | Value |
|---|---|
| Visual reference | <https://kanakku.dreamstechnologies.com/html/> |
| Vendor | Dreams Technologies (Kanakku — Invoice & Billing Management Admin Dashboard, HTML edition) |
| Version at audit | `v2.1.8` (per the demo footer, read 2026-09-23) |
| Languages in the demo | English, German, French, Arabic (RTL) |
| Layouts in the demo | Default, Single, Mini, Horizontal, Transparent, Without header |
| Modes | Light + Dark |
| Page families observed | Dashboards (4), sales & invoicing, inventory & purchases, finance & accounts, manage/operations (users, roles, tickets, audit), reports (sales/purchase/inventory/finance/user + report builder), settings (~40 screens), CMS, UI kit, forms, tables, charts, icons, auth screens |

The demo is a **commercial template**: the layout and information architecture are the
reference; its asset files are not vendored here without a purchase (see the license gate in
the plan, §2).

## What this variation is

A re-implementation of the Kanakku **structure** — shell, page families, table/filter/report
rhythm — on the Custom Platforms theme engine, for Operit's billing/invoicing surfaces. It is
**token-only at the engine layer** (same rule as every other variation): one token partial +
one `[data-theme]` activation block, zero changes to existing components.

It is not a second CSS framework. Kanakku's Bootstrap/jQuery/plugin layer is deliberately **not**
carried over — Operit's canonical stack stays Astro 5 + Tailwind 4 + React islands + the
`op-*` SCSS theme library. See the plan's §3 for the port/reject split.

## Files

```text
theme/
├── README.md                              # this file — source + clone map
├── _index.scss                            # variation entry (banner + imports)
├── tokens/
│   ├── _op-theme-theme.scss               # --op-theme-* token vocabulary (source: --op-theme-*)
│   └── _op-theme-breakpoints.scss         # $op-theme-breakpoints map + up()/down()/between() mixins
├── components/
│   ├── _op-theme-shell.scss               # app shell (sidebar + topbar + content), responsive + RTL
│   ├── _op-theme-cards.scss               # page head, KPI cards, sections
│   ├── _op-theme-table.scss               # table-first surface + card mode below 992px
│   ├── _op-theme-forms.scss               # fields, filters, sticky save bar
│   └── _op-theme-status.scss              # status chips, badges, empty/notice states
├── responsive/
│   └── _op-theme-responsive.scss          # ladder gutters, density, print, reduced motion
├── utilities/
│   └── _op-theme-palette.scss             # token swatch grid for the reference index
└── templates/
    ├── README.md                          # page catalog → Operit route map (clone order)
    ├── assets/{_preview-entry.scss,theme.css}
    └── pages/{index,dashboard,invoices,customers,settings,auth}.html
```

## Token values

`tokens/_op-theme-theme.scss` carries the **measured** reference values (2026-11-03): palette
(`#7539FF` primary, `#051321` ink, `#F7F8F9` canvas, `#E2E4E6` border), shell metrics
(276px / 70px / 55px), the three-value shadow scale, 12–20px padding rhythm and the 5px control
radius. Where the measured accent was too light to carry text, the token uses a darkened
AA-compliant variant and the comment records the original hex.

Contrast is computed, not assumed: ink 17.6:1, muted 5.4:1, link 9.8:1, white-on-primary 5.6:1,
status colors ≥4.7:1, dark ink 14.5:1, dark muted 6.6:1. The plan's audit table (A1–A4) holds
the full record and confirms no vendor asset is vendored.

## Importing

```scss
/* Product SCSS entry (Operit) */
@import 'theme/default';
@import 'theme/crm';       // data-dense base components
@import 'theme/theme';     // billing/invoicing variation (this directory)
@import 'theme/engine';    // semantic aliases + runtime switching
```

Once the engine block exists, switching is a single attribute:

```html
<html data-theme="theme" data-brand="loop" lang="en">
<html data-theme="theme" data-brand="loop" class="dark" lang="ar" dir="rtl">
```
