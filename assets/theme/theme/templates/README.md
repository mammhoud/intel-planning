# Theme Templates — Reference HTML

HTML reference pages for the `theme` variation. They are **authored** references built on
this variation's classes and tokens — not copies of the vendor's markup (see the license gate
in `POS/docs/plans/operit/theme-and-responsive-ui-plan.md` (POS submodule, branch `v1`) §2).

## Clone order (page catalog → Operit route)

| # | Reference page family | Operit route | Wave |
|---|---|---|---|
| 1 | Admin dashboard (stat cards, revenue/expense chart, recent invoices, quick actions) | `/overview/` | 1 |
| 2 | Invoices list + create + invoice details (status chips, filters, totals) | `/finance/`, `/invoices/` | 1 |
| 3 | Customers list + customer details + statements | `/crm/companies/`, `/crm/contacts/` | 2 |
| 4 | Deals/pipeline equivalent (kanban) | `/crm/deals/` | 2 |
| 5 | Expenses + expense categories + recurring | `/finance/`, `/expenses/` | 2 |
| 6 | Payments received + online payments + refunds | `/payments/` | 2 |
| 7 | Reports family (sales/purchase/inventory/finance/user + report builder) | `/attribution/reports/`, `/reports/` | 3 |
| 8 | Settings family (prefixes, tax rates, currencies, payment methods) | `/settings/*` | 3 |
| 9 | Users + roles & permissions + audit logs | `/settings/members/`, `/settings/audit/` | 3 |
| 10 | Auth screens (login, register, forgot/reset, 2-step, lock screen) | `/account/*` | 3 |
| 11 | UI kit (base UI, advanced UI, forms, tables, charts, icons) | design-system index, not a route | 4 |
| 12 | Layouts (single, mini, horizontal, transparent, without header, RTL, dark) | shell variants | 4 |

## Files

Pages present (wave 1–3 of the catalog above):

```text
templates/pages/index.html             # visual index: page links, measured palette, ladder note
templates/pages/dashboard.html         # stat cards, invoice table, activity list
templates/pages/invoices.html          # filter shelf, chips, totals row, empty state
templates/pages/customers.html         # customer cards with deltas and owners
templates/pages/settings.html          # form grid, checkbox row, sticky save bar
templates/pages/auth.html              # account shell variant, inline error + notice
templates/assets/theme.css             # compiled variation (the only stylesheet the pages load)
templates/assets/_preview-entry.scss   # import entry for that CSS
```

Regenerate the stylesheet after any token/component change:

```bash
npx sass --no-source-map --load-path=assets/theme \
  assets/theme/theme/templates/assets/_preview-entry.scss \
  assets/theme/theme/templates/assets/theme.css
```

Then open `templates/pages/index.html` directly — no server and no build step.

## Rules

1. **Standalone.** Open the file directly in a browser — no bundler, no framework, no CDN
   dependency beyond the local theme CSS.
2. **Token-only styling.** Every color/spacing value comes from `--op-theme-*`; a hard-coded
   hex is a gate failure (`make theme-check`).
3. **Both directions.** Each page is checked in `dir="ltr"` and `dir="rtl"`, light and `.dark`.
4. **The responsive ladder is exercised, not assumed.** Each page is screenshotted at the
   breakpoint set in the variation's `_op-theme-breakpoints.scss` (320/360/414/480/576/640/
   768/820/992/1024/1200/1280/1440/1536/1920/2560).
5. **No vendor assets.** Icons are inline SVG; fonts come from the project's fontsource
   packages.
