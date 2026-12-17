# Operit Solo Sale Page Redesign Plan

**Status:** In progress; approved for implementation  
**Reference:** `/Users/mammhoud/Workspace/pos-designs` (FlyonUI/Tailwind POS prototype)  
**Target:** `POS/solo/src/app/pages/pos/Sale.tsx` and its existing `sale/` components  
**Scope:** Solo sale-page feature parity with compatible prototype interactions,
visual redesign, and locale completion; preserve Solo order, pricing,
persistence, and checkout contracts. Main edition parity is tracked separately
below because its delivery and server-backed workflows differ.

## Goal

Bring the Solo sale workspace in line with the reference prototype: the product
catalog is the default workspace, while the current order is reachable from a
floating cart dock and opens in a compact preview or full order drawer. Keep the
real Operit workflows and data model; the prototype is a visual/interaction
reference, not a data or payment implementation.

## Non-goals and boundaries

- Do not add delivery, licensing, pro features, or server dependencies to Solo.
- Do not change sale persistence, Rust commands, pricing/tax computation, receipt
  generation, payment processing, or customer/employee assignment semantics.
- Do not persist preview visibility or pin state; each fresh page load starts
  with the preview collapsed.
- Do not copy the prototype’s demo catalog, browser storage, or simulated
  checkout into Operit.
- Do not add tests as part of this task. Run existing focused tests and type
  checks to catch regressions.
- Do not copy demo-only sample inventory, browser-only persistence, simulated
  transactions, prototype branding, or FlyonUI runtime dependencies.
- Do not move Main-only features into Solo (delivery zones/fees, multi-branch,
  cloud/server, licensing, pro reporting, or server-managed settings).

## Prototype feature inventory and edition mapping

| Prototype surface | Main | Solo |
|---|---|---|
| Search by name/SKU/barcode and scanner keyboard wedge | Keep and polish | Keep and polish |
| Responsive category rail/chips; Popular, Best Sellers, New, Offers | Add or complete where product data supports it | Add or complete where product data supports it |
| Favorites, in-stock/on-sale filters, grid/list layout | Add or complete | Add or complete |
| Product cards with SKU/category/price/stock/offer/in-cart state | Add or complete using real catalog data | Add or complete using real catalog data |
| Floating cart dock, collapsed-by-default preview, temporary hover reveal | Adopt | Adopt |
| Pin/unpin preview into desktop rail; responsive full order drawer | Adopt | Adopt |
| Shared order model for preview, drawer, totals, and checkout | Preserve current hooks/state | Preserve current hooks/state |
| Customer, table/order context, notes, line quantity/removal | Preserve and expose in drawer | Preserve supported Solo order context and line actions |
| Discounts, hold/restore held orders, checkout/payment | Keep real production flows; expose from preview/drawer | Keep only existing Solo-supported flows; do not simulate missing payment behavior |
| Receipt view/print and completion feedback | Preserve real receipt/invoice flows | Preserve real receipt/PDF flows |
| Settings/help/keyboard shortcuts/toasts | Use existing app-level routes and dialogs | Use existing Solo settings/help/shortcuts |
| Delivery order type and delivery fee | Retain, fully translated | Explicitly exclude |

Before implementing each feature, compare the current edition implementation;
do not duplicate a feature already present. Do not introduce a prototype-only
business capability merely to match a demo control.

## Shared visual standard

Use each edition's existing theme tokens and semantic color utilities as the
source of truth. Apply this visual treatment consistently to the sale page and
its overlays rather than importing the prototype's Tailwind/FlyonUI stack:

- **Surface hierarchy:** page canvas uses the theme background; catalog/filter
  surfaces use a clearly distinct raised surface; product/order cards use the
  strongest neutral surface. Selected, hovered, disabled, and destructive
  states must remain distinguishable without relying on shadow alone.
- **Contrast:** text and icons must remain legible against their immediate
  backgrounds. Do not pair near-identical foreground/background colors; keep
  secondary text readable, maintain visible borders on adjacent surfaces, and
  use semantic success/warning/error colors with adequate contrast. Test light,
  dark (if supported), and Arabic RTL themes.
- **Radius:** use the existing design-system radius scale. Use small radii for
  compact controls, medium radii for inputs/tabs, and larger radii for product
  cards, drawers, and dialogs; avoid arbitrary per-element values.
- **Shadows:** use a subtle elevation shadow for cards and a stronger but soft
  shadow for floating preview/drawer overlays. Avoid shadows that reduce text
  contrast or substitute for borders; use the existing token scale where
  available.
- **Focus and motion:** preserve a visible focus ring, clear hover/pressed
  states, reduced-motion support, and restrained transitions. No hover-only
  affordance for touch-critical actions.
- **Responsive geometry:** no horizontal overflow; pinning must reflow the
  catalog on wide screens and become a bounded overlay on narrow screens.

If an edition lacks appropriate shared tokens, first locate its existing CSS
variables/design-system components and extend those rather than hardcoding
unrelated colors, radii, and shadows in `Sale.tsx`.

## Approved experience — Solo

1. Show the product catalog at full available width by default, with search,
   categories, product tabs, stock/price details, favorites, and current order
   type controls retained.
2. Keep the order preview collapsed on initial render. A floating cart control
   opens/closes a compact, live preview; a dedicated pin control keeps it open
   on wide screens. Escape hides an unpinned preview.
3. The preview and full drawer read from the existing cart and checkout state;
   do not create a second order model.
4. A **Details** action opens a full order drawer for item quantity/removal,
   customer and order context, notes, discounts, and the existing checkout
   actions.
5. Preserve existing completion, customer, success, invoice, PDF, and keyboard
   shortcut dialogs/sheets. Place them above the new drawer using a deliberate
   overlay stack and keep their focus/close behavior intact.
6. Support the existing Solo order types: dine-in, takeaway, extra order, and
   dated order. The removed delivery flow must not reappear.
7. On desktop, a pinned preview becomes a non-overlapping right-side panel and
   the catalog reflows into remaining width. On narrow screens, the preview and
   full drawer are viewport-bounded overlays; product controls remain usable.
8. Keep every new user-facing label in all shipped Solo locale resources
   (`en`, `ar`, `de`, `es`, `fr`), and use the current `useTranslation`
   patterns.

## Implementation sequence — Solo

### 1. Inventory current behavior and seams

- Read `Sale.tsx`, its imported components, hooks, and current `Sale.test.tsx`.
- Map which existing surfaces are the order ticket, checkout summary, product
  catalog, and dialogs; identify the smallest reusable components to compose.
- Confirm existing order type, permission, focus, and keyboard contracts before
  moving markup.
- Compare against the prototype inventory above and mark each compatible
  control as present, missing, or intentionally excluded.

### 2. Introduce the workspace presentation state

- Add UI-only state for preview visibility, pinning, and full-drawer visibility
  at the sale-page boundary (or a small dedicated hook if it materially reduces
  page complexity).
- Initialize all presentation state as collapsed/unpinned, independent of
  persisted cart contents.
- Preserve one source of truth: existing cart, checkout, totals, and customer
  state are passed into each presentation surface.

### 3. Recompose catalog and order surfaces

- Make the catalog the main full-width content area.
- Extract/reuse the current order ticket and checkout/breakdown into the compact
  preview and full drawer without duplicating calculations or submit handlers.
- Add accessible cart and pin controls with localized names, item count, and
  correct pressed/expanded state.
- Ensure preview hover behavior is supplemental; click/tap is the primary
  interaction and works on touch devices.

### 4. Add responsive and interaction behavior

- Wide desktop: pinned preview occupies a right-side rail and catalog width
  adjusts; never cover product controls.
- Tablet/mobile: use a bounded drawer, safe-area-aware spacing, scrollable order
  details, and comfortably tappable controls.
- Support Escape, outside click where appropriate, focus return, visible focus,
  and reduced-motion preferences. Do not close the checkout/customer modal when
  interacting with the order drawer.

### 5. Translation and visual consistency

- Reuse existing translation keys where their meaning matches; add missing keys
  to each shipped locale file.
- Do not display fallback English alongside the selected language or hardcode
  visible English in the new surface.
- Reuse Solo theme tokens/components and avoid importing FlyonUI or prototype
  CSS into the app.
- Apply the shared visual standard above, especially contrast between adjacent
  page/card/selected surfaces and consistent elevation/radius.

### 6. Verification and review

- Run `pnpm test -- src/test/pages/pos/Sale.test.tsx` and
  `npx tsc --noEmit` in `POS/solo`.
- Run the existing Solo full test suite if practical; do not add tests under this
  approved scope.
- Review desktop/mobile layout, keyboard flow, Arabic RTL, all supported
  locales, and all sale type branches against the reference behavior.
- Check that the Solo edition boundary still passes and no delivery references
  were reintroduced.

## Acceptance criteria

- Fresh load has a full-width product workspace and a collapsed cart preview.
- Cart dock and pin controls are keyboard- and touch-operable and correctly
  announce item count and expanded/pinned state.
- Preview, drawer, and checkout always reflect the same cart and calculated
  totals.
- Existing sale completion, receipt, customer, and order-type behavior remains
  functional.
- Pinned desktop preview does not obscure the catalog; narrow viewports keep
  order actions reachable without horizontal overflow.
- All shipped locales use matching translations, with Arabic direction/layout
  preserved.
- No Solo delivery, cloud, licensing, or pro surface is introduced.

## Risks to watch

- `Sale.tsx` owns multiple dialogs and a dense amount of UI state; keep the
  change presentation-only and avoid broad hook refactors.
- Overlay stacking and focus restoration can regress checkout/customer flows.
- On small screens, moving the cart out of the permanent layout must not hide
  essential payment or total information once the drawer is open.
- Existing CSS and responsive classes may assume the current two-panel layout;
  verify at real breakpoints rather than relying only on desktop screenshots.

## Main edition follow-up plan

Apply the same prototype feature inventory and shared visual standard to
`POS/main/src/app/pages/pos/Sale.tsx` and its existing
`POS/main/src/app/pages/pos/sale/` components. Main is not a copy of Solo: retain
delivery, delivery fee/zones, server/local mode contracts, permissions, coupon,
employee assignment, invoices, and all current payment behavior.

1. Audit current Main catalog controls, `SaleSidebar`, held-order flow, checkout,
   keyboard shortcuts, receipt/invoice surfaces, and existing translations.
2. Make the product workspace the default full-width canvas. Keep current cart
   and checkout state as the only source of truth; preview and drawer are
   alternate presentations of existing state.
3. Add the hidden-by-default floating dock and live compact preview; implement
   pin/unpin wide-screen rail, hover reveal as a nonessential pointer
   enhancement, explicit touch/click controls, Escape, focus return, and
   responsive order drawer.
4. Ensure preview/drawer expose the applicable existing quick actions: hold,
   order details, checkout; drawer exposes line editing, customer/table/notes,
   delivery context, discount/coupon, employee assignment, totals, and payment
   entry without changing business rules.
5. Compare catalog against prototype controls and add only missing, data-backed
   search/category/tab/favorite/stock/offer/layout behavior. Do not invent
   product flags or alter inventory semantics; where backend data lacks a
   prototype facet, omit or derive it only from an existing supported field.
6. Keep app settings/help/held orders/receipt/keyboard shortcuts routed through
   existing real components. Add missing visible labels to all shipped Main
   locales (`en`, `ar`, `de`, `es`, `fr`), including delivery-specific wording.
7. Apply the shared visual standard and verify contrast, theme behavior,
   responsive layout, RTL, overlay stacking, and preserved delivery workflows.
8. Run existing focused sale tests and TypeScript check; no new tests are in
   scope. Do not run destructive data, migration, seed, or release commands.

### Main acceptance criteria

- Main has the prototype's compatible, data-backed sale workspace controls and
  hidden-by-default order preview/drawer behavior.
- Delivery remains available and its type, fees, zone rules, translations, and
  checkout behavior remain intact.
- No demo data, simulated checkout, or duplicate cart/totals state is added.
- Sale-page colors, surface contrast, elevation, radii, focus states, and motion
  follow the existing Main theme/design system and the standards above.
- All visible sale labels use the selected locale in every shipped language.

## Follow-up: UI architecture cleanup across active POS editions

**User-requested follow-up; execute after the sale redesign and pre-existing
session tasks are verified.** Scope is frontend UI architecture in active
editions only: `POS/solo/`, `POS/main/`, and `POS/cloud-server/`. Do not include
retired `POS/archive/premium/` or backend/Rust reorganization in this phase.

### Design constraints

- Begin with an inventory of routes/pages, components, hooks, shared UI
  packages, and import direction in each active edition. Inspect each edition's
  nearest `AGENTS.md` before moving files.
- Prefer React composition, focused components, typed props, and hooks for UI
  orchestration. Do not introduce class-based OOP where it conflicts with React
  conventions; use existing domain objects/services at their own boundaries.
- Move a component only when there is a clear owner and stable API. Reuse
  cross-edition UI from `POS/packages/design-system/` only when its styling,
  accessibility, dependency, and runtime contract genuinely fits all consumers.
  Keep edition-specific behavior in edition-local adapters/components.
- Use explicit component layers (page composition → feature components → shared
  UI primitives); avoid circular imports, barrel re-export shims, duplicated
  source trees, and components that combine data fetching, business rules, and
  presentation without need.
- Make the work incremental by feature family, not a repository-wide rename or
  move. Preserve routes, permissions, localization, keyboard/focus behavior,
  desktop/mobile behavior, and all current backend/native contracts.
- Do not add tests under the current session constraint; run existing focused
  checks after each independently reviewable feature family.

### Ordered work

1. Create an inventory and dependency map for each edition; record current
   oversized pages, duplicate UI, and candidate stable shared components.
2. Establish a target file/layout proposal and import-boundary rules; review it
   against the existing edition guidance before moving files.
3. Extract the sale page's presentation-only components and state orchestration
   into focused files. Keep data/API hooks edition-local and preserve one source
   of truth for order/cart state.
4. Audit existing shared POS design-system components; improve or add only
   generic primitives needed by multiple active editions. Avoid sharing
   edition-specific workflows or backend contracts.
5. Apply the same component-boundary rules to the next highest-churn UI areas
   per edition, prioritizing duplicated presentation and oversized route
   components; do not broaden into unrelated feature rewrites.
6. Validate import direction, route references, translations, responsive/RTL
   behavior, and each edition's existing type/build checks. Document any
   intentionally edition-specific duplication.

This follow-up needs its own file-move map and review checkpoint before the
first UI file is relocated; do not treat the checklist as authorization for a
blind whole-repository refactor.

## Current implementation checkpoint

- Main and Solo now have catalog-first sale layouts, a hidden-by-default cart
  dock, a compact live total/items preview, pin/close controls, and paths to
  existing real detail/checkout surfaces. Pinned preview is presentation-only
  and does not persist.
- Cart preview can be pinned/unpinned from its control or by double-clicking the
  dock. Escape hides an unpinned preview; `/` focuses product search and
  Ctrl/Cmd+Enter opens the responsive order/checkout surface.
- The Main catalog's existing modal remains available as an expanded browsing
  surface; the default catalog workspace uses the same real product/card/filter
  implementation.
- Solo's existing product grid is now visible as the default workspace; order
  editing and checkout are moved into its on-demand drawer. Delivery remains
  absent from Solo.
- Added localized keyboard-shortcut, pin, and unpin labels to all five locale
  files in Main and Solo. Locale JSON/key-parity checks pass.
- Existing focused sale suites passed after the catalog rendering adjustment:
  Main 26/26; Solo 26/26. TypeScript checks were run for both editions.

Still outstanding before calling the prototype audit complete:

- Held-order save/restore is present in the browser-only prototype but neither
  active desktop edition currently has an order-hold domain/API contract. Add a
  real SurrealDB-backed hold/restore lifecycle (not browser-localStorage) only
  after mapping current sale/order persistence and permission rules in both
  editions.
- The prototype's Popular/Best Sellers/New/Offers tabs, favorites, in-stock and
  on-sale facets, and stock badges rely on demo-only product flags. Main/Solo
  catalog models currently do not carry those flags or stock quantity. Do not
  fabricate these values; map each facet to an existing authoritative source or
  explicitly omit it with a documented reason.
- Verify the responsive/RTL visuals in the running app; type checks and unit
  tests do not establish visual correctness.
- Complete the broader locale review and the requested UI architecture cleanup
  after these behavior gaps and other session tasks are resolved.
