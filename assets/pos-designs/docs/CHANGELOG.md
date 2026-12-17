# Changelog

## 1.2 · FlyonUI and hidden-by-default current order

- Integrated FlyonUI with Tailwind CSS v4 through Vite and npm; replaced the Play CDN setup with a production-capable build pipeline.
- Added FlyonUI semantic component classes to product cards, buttons, badges, inputs, and the floating order preview.
- Removed the persistent desktop Current order column and the fixed mobile order bar.
- Added a dedicated floating pin button beside the cart icon; pinning opens and keeps the compact order preview visible.
- Kept click/tap toggling, desktop hover reveal, double-click pinning, in-panel pin control, and close behavior.
- Made the preview collapsed on every fresh page load and excluded preview visibility from persisted UI state.
- Kept the full order drawer available through the preview Details action on every screen size.
- Updated the README, cashier guide, component reference, data model, and production remarks.

## 1.1 · Live order preview and handoff documentation

- Added floating order preview with product lines, quantities, order context, tax, discount, delivery fee, and total.
- Added mouse hover reveal, click/touch toggle, double-click pin/unpin, in-panel pin control, and contextual help.
- Reused existing cart action handlers for preview quantity controls, holding, full cart access, and checkout.
- Added contextual tooltips to high-frequency controls and an in-app help/remarks guide.
- Added transitions for preview reveal, catalog cards, and drawer entry; honors reduced-motion preferences.


## v1.3.0 — Right-side pinned order workspace

- Changed the pinned order preview from a floating overlay into a right-side panel on desktop.
- Reserved horizontal space in the product workspace while the panel is pinned, preventing it from covering products.
- Added responsive right-drawer behavior below 900px.
- Hid floating dock controls while pinned; unpin and close remain available in the panel header.
- Added reduced-motion-aware layout transitions and implementation notes.
