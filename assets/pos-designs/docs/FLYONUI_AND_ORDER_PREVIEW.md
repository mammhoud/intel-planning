# FlyonUI Setup and Order Preview Behavior

## FlyonUI build integration

The app uses FlyonUI through npm rather than a browser CDN.

1. `package.json` declares FlyonUI, Tailwind CSS v4, the official Tailwind Vite plugin, and Vite.
2. `vite.config.js` registers `@tailwindcss/vite`.
3. `src/app.css` imports Tailwind, activates FlyonUI with `@plugin "flyonui"`, imports FlyonUI's variants, and scans both application templates and FlyonUI's component source.
4. `src/main.js` imports the compiled stylesheet and FlyonUI's JavaScript bundle before loading the POS module.
5. Semantic component classes used by the UI include `btn`, `btn-primary`, `btn-success`, `btn-outline`, `btn-circle`, `btn-ghost`, `card`, `badge`, and `input`.

The app retains a small custom CSS layer for POS-specific motion, the floating preview positioning, keyboard focus, tooltips, scrollbars, print output, and reduced-motion behavior.

## Current order visibility contract

The full cart is not part of the persistent desktop or mobile layout. The old right-side cart column and bottom cart bar have been removed. The full cart remains available inside `#cartDrawer`, rendered into `#cartDrawerContent` only when requested.

### Default state

- `#orderPreviewPanel` starts with `aria-hidden="true"` and no `is-visible` class.
- `#orderPreviewWidget` remains visible as the floating access dock.
- The small `#orderPreviewDockPin` button is the direct pin-and-open control.
- `#orderPreviewBtn` is the cart icon that toggles the preview.
- A fresh page load always sets `state.previewPinned` to `false`, regardless of any older stored value.
- `persist()` writes `previewPinned: false`, keeping panel visibility out of persisted user data.

### Interaction states

| State / event | Expected result |
|---|---|
| Page initialization | Panel closed and hidden from assistive technology |
| Mouse enters dock | Preview opens temporarily unless already pinned |
| Mouse leaves dock | Preview closes after a short delay unless focus is inside or the preview is pinned |
| Cart button click | Toggle preview visibility when unpinned |
| Cart button double-click | Toggle pinned state |
| Floating pin button click | Pin and open; second click unpins and collapses |
| Pin button in panel | Toggle the same pinned state |
| Close button | Unpin if needed, then hide |
| Details | Unpin/hide the compact preview and open the full cart drawer |
| Escape | Hide an unpinned preview |
| New browser page load | Start collapsed regardless of the previous page's pinned state |

### Single-source order data

`orderPreviewMarkup()` and `cartPanelMarkup()` read the same `state` object. The preview uses existing `data-cart-action` delegation for quantity changes and existing `data-preview-action` handlers for Hold, Details, and Checkout. No additional cart state or pricing calculation is introduced.

## UX notes

- The pin dock button is always present, so a cashier does not have to hover to reveal a hidden cart.
- The cart icon remains a compact toggle, which works with mouse and touch.
- The full drawer is the detailed editing surface; the floating preview is a quick status/adjustment surface.
- Closing the drawer or preview does not clear the order.
- Only a successful simulated checkout clears the cart in the demo.

## Library references

- [FlyonUI official website](https://flyonui.com/)
- [FlyonUI npm package and installation notes](https://www.npmjs.com/package/flyonui)
- [Tailwind CSS Play CDN documentation](https://tailwindcss.com/docs/installation/play-cdn)


## Pinned panel layout update (v1.3)

The pinned state is now a true right-side workspace on desktop rather than an overlay positioned above the floating dock. At viewport widths of 900px and above, the catalog main element reserves the panel width plus a 20px gutter. The order panel is fixed to the right edge of the centered 1920px application canvas and stretches between the header and lower viewport edge. Product cards automatically reflow in the narrowed catalog.

At widths below 900px, the panel becomes a right-side drawer bounded by the viewport; this avoids compressing the product grid into unusable columns. The panel header is the only pin/close control while docked, and the floating cart controls are hidden until the cashier unpins the panel.

**Maintenance note:** `src/pos.js` toggles `body.order-preview-docked` when the pin state changes. All positioning, layout reservation, animation, and breakpoints are centralized in `src/app.css`. If the header height or max content width changes, update the `top: 88px` offset or `--pos-content-max` token there.
