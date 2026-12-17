# Structa POS Demo · FlyonUI Edition

A responsive, single-page point-of-sale demo built with **Tailwind CSS v4**, **FlyonUI**, **Vite**, and vanilla JavaScript. The catalog is the primary workspace; the current order is hidden until the cashier opens it from the floating cart/pin controls.

> **Demo boundary:** this is a browser-only front-end prototype. Product stock, held orders, completed receipts, register settings, and the current cart are stored in the current browser profile. No live database, payment gateway, tax authority, printer bridge, or cash drawer is connected.

## 1. Requirements and startup

Use Node.js 20 or newer and npm.

```bash
npm install
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`.

Create a production build with:

```bash
npm run build
npm run preview
```

Vite writes the compiled application to `dist/`. Deploy the contents of `dist/` to a static host or serve them from a Django static-files route.

## 2. FlyonUI + Tailwind integration

FlyonUI is installed as an npm dependency and compiled with Tailwind CSS v4. This project intentionally does **not** use Tailwind's Play CDN because the FlyonUI plugin and package source scanning need the build pipeline.

- `vite.config.js` activates `@tailwindcss/vite`.
- `src/app.css` imports Tailwind, enables `@plugin "flyonui"`, imports FlyonUI variants, scans the app and FlyonUI sources, and defines the Structa theme tokens.
- `src/main.js` imports the app stylesheet, FlyonUI's JavaScript bundle, and the POS behavior module.
- The UI uses FlyonUI semantic classes such as `btn`, `btn-primary`, `btn-success`, `btn-outline`, `card`, `badge`, and `input`, combined with Tailwind utilities for the product-specific layout.

To update the UI library, change the dependency in `package.json`, run `npm install`, and run `npm run build` to verify the package integration.

## 3. Current-order visibility: hidden by default

There is no persistent right-side cart column and no always-visible mobile cart bar. The catalog receives the full available content width. A floating dock at the lower-right is the only default order entry point.

| Control | Behavior |
|---|---|
| Floating cart button | Click/tap to open or close the compact order preview |
| Hover over the floating dock | Temporarily reveals the preview on mouse/trackpad devices |
| Double-click the cart button | Pins or unpins the preview |
| Dedicated pin button beside the cart | Opens and pins the preview; click again to unpin and collapse |
| Pin inside preview | Pins/unpins the same panel |
| Close control | Closes the preview and clears its pinned state |
| Details action | Opens the full current-order drawer for customer, notes, quantity, discount, and checkout actions |
| Escape | Hides an unpinned preview and closes active dialogs/drawers |

**Startup rule:** every fresh page load starts with the order preview collapsed, even if the user pinned it during a previous session. The pin state is a view preference and is deliberately excluded from persisted UI state. Cart contents and normal POS demo data remain stored as before.

The panel is rendered from the same state as the full order drawer. Product lines, quantities, customer/table context, notes, discount, tax, delivery fee, and total stay synchronized; there is no duplicate order model.

### 3.1 Pinned preview layout (v1.3)

Pinning the order preview now changes the layout instead of leaving a floating card above the catalog:

- At widths of 900px and above, the preview becomes a fixed right-side panel, aligned to the right edge of the centered app canvas.
- The main catalog width is reduced by the panel width plus a gutter. Product cards reflow into the available space, so the pinned panel does not cover the product grid.
- The floating cart and dock pin controls are hidden while the side panel is pinned; the panel header provides the unpin and close controls.
- Below 900px, the panel behaves as a right-side drawer bounded by the viewport. A full side-by-side layout is intentionally avoided on narrow screens because it would leave too little room for product cards.
- Unpinning returns the preview to its original floating, hover/tap behavior.

The layout is implemented in `src/app.css` and activated by the `order-preview-docked` body class in `renderOrderPreview()` inside `src/pos.js`.

## 4. Application capabilities

| Area | Capabilities |
|---|---|
| Register header | Search, barcode/SKU lookup, order type, favorites, held orders, settings, help |
| Product workspace | Responsive category navigation, Popular / Best Sellers / New / Offers, grid/list layout, stock labels, favorite products |
| Order preview | Floating hidden-by-default preview, live line items, editable quantities, order context, totals, pin/unpin, hide |
| Full order drawer | Full-width/side drawer on demand, item removal and quantity editing, customer and order notes, clear, discount, hold, checkout |
| Held orders | Save, restore, and delete local demo orders |
| Checkout | Cash, card, and wallet simulation; cash received and change calculation |
| Receipts | Local transaction record and browser-printable receipt |
| Register settings | Store label, cashier, currency, tax, delivery fee, demo reset |
| Documentation | In-app help, cashier guide, component reference, data model, production remarks |
| Persistence | Browser `localStorage` for cart, catalog, inventory, held orders, settings, and receipts |

## 5. Responsive behavior

| Viewport | Layout |
|---|---|
| Wide desktop | Category rail beside the catalog; floating order dock; no fixed cart column |
| Laptop | Catalog uses the available width; category rail adapts at the large breakpoint |
| Tablet | Horizontal category chips and a viewport-bounded order drawer/preview |
| Mobile | Single-column catalog, horizontal filters/categories, floating cart/pin dock, full-screen order drawer when requested |
| Narrow mobile | Preview width and height are constrained to the viewport; dock controls remain separately tappable |

The screen includes focus-visible states, keyboard navigation affordances, responsive scrolling, reduced-motion support, and safe viewport sizing for the order preview and drawers.

## 6. Cashier workflow

1. Choose Dine-in, Takeaway, or Delivery.
2. Search by name, SKU, or barcode, or browse the categories and product tabs.
3. Select a product card to add it to the current order.
4. Open the floating cart preview or pin it open to inspect the live order.
5. Choose **Details** to open the full order drawer for customer, table, notes, quantity, discounts, hold, or checkout actions.
6. Complete the simulated checkout and print the demo receipt if needed.

## 7. Keyboard controls

| Shortcut | Action |
|---|---|
| `/` | Focus product search when no text-entry control is active |
| `Ctrl/Cmd + Enter` | Open checkout on wide screens or open the full order drawer on smaller screens |
| `Esc` | Close the active dialog/drawer and hide an unpinned order preview |
| Double-click floating cart | Pin or unpin the compact preview |

## 8. Project structure

```text
structa-pos-flyonui/
├── index.html
├── package.json
├── vite.config.js
├── README.md
├── src/
│   ├── app.css       # Tailwind v4 + FlyonUI plugin + theme tokens
│   ├── main.js       # CSS, FlyonUI runtime, and POS entry point
│   └── pos.js        # POS state, rendering, and interaction logic
└── docs/
    ├── CHANGELOG.md
    ├── COMPONENT_REFERENCE.md
    ├── DATA_MODEL.md
    ├── FLYONUI_AND_ORDER_PREVIEW.md
    ├── REMARKS_AND_PRODUCTION.md
    └── USER_GUIDE.md
```

## 9. Demo data and storage

The starter catalog and prices are sample values. The application stores demo data under:

```text
structa-pos-demo-v2
```

Storage is scoped to the current browser origin/profile. It is not shared between cashiers, devices, or branches. The order preview visibility/pin state is not persisted and always starts closed.

## 10. Production checklist

Before production, connect authenticated services and server-side validation for catalog, stock, pricing, orders, discounts, taxes, and payments. Add role-based permissions, audit history, idempotent checkout, offline sync/reconciliation if required, receipt numbering and tax-compliant layouts, and a printer/cash-drawer bridge. Compile and host static assets using the Vite build; do not use development-only CDN tooling in production.
