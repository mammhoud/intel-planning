# Component and Code Reference

The POS is organized as a Vite application with a compact HTML shell and JavaScript source module. This reference maps the UI regions to their main IDs and functions.

## Screen regions

| Component | Primary element / ID | Responsibility |
|---|---|---|
| App shell | `#app` | Root layout and stacking context |
| Header | `header` | Brand, search, order type, favorites, held orders, settings, help |
| Product search | `#searchInput`, `#scanHintBtn` | Search by name/SKU/barcode and scanner keyboard input |
| Category navigation | `#desktopCategories`, `#mobileCategories` | Responsive category navigation |
| Product tabs | `#productTabs` | Popular, Best Sellers, New, Offers |
| Product catalog | `#productsGrid`, `#emptyProducts` | FlyonUI card-based product controls and empty state |
| Order dock | `#orderPreviewWidget` | Floating order access dock, always visible |
| Cart toggle | `#orderPreviewBtn` | Opens/closes the compact preview |
| Dedicated pin control | `#orderPreviewDockPin` | Opens and pins the preview; toggles to collapse when already pinned |
| Compact order preview | `#orderPreviewPanel`, `#orderPreviewContent` | Hidden-by-default live cart summary |
| Preview pin/close | `#previewPinBtn`, `[data-preview-action="close"]` | Pin/unpin and hide preview |
| Full order drawer | `#cartDrawer`, `#cartDrawerContent` | Full order editing surface opened through Details or the responsive shortcut |
| Modal host | `#modalHost` | Reusable dialogs for settings, payment, discounts, details, held orders, and receipts |
| Toast host | `#toastHost` | Transient feedback and warnings |

There is deliberately no persistent `#desktopCart`, no fixed mobile cart bar, and no always-visible order column.

## State model

The top-level `state` object is initialized by `freshState()` and restored by `loadState()`. `persist()` stores the business/demo data in `localStorage`; it always writes `previewPinned: false`. The preview is not a separate order model: it reads directly from `state.cart`, `state.products`, `state.discount`, and order metadata.

See [Data model](DATA_MODEL.md) for key fields.

## Function map

| Function | Purpose |
|---|---|
| `freshState()` | Creates the initial demo state and sample product catalog |
| `loadState()` / `persist()` | Safely restore and save local browser data; preview visibility is not persisted |
| `totals()` | Calculates subtotal, discount, delivery, tax, total, and item count |
| `renderCategories()` | Renders desktop and mobile category controls |
| `filteredProducts()` | Applies query, category, tab, favorites, and stock filters |
| `renderProducts()` | Renders FlyonUI card-based product controls and layout |
| `cartPanelMarkup()` | Returns the full cart markup used in the drawer |
| `orderPreviewMarkup()` | Returns compact preview line items, order details, and summary |
| `renderOrderPreview()` | Refreshes preview content and both pin affordances |
| `setOrderPreviewVisible()` | Changes visible/hidden state and ARIA attributes |
| `setOrderPreviewPinned()` | Pins/unpins the panel for the current page session |
| `scheduleOrderPreviewHide()` | Applies a short close delay after pointer/focus leaves the dock |
| `openCartDrawer()` | Opens the full cart drawer and closes/unpins the compact preview |
| `renderCart()` | Refreshes drawer content, preview, held count, and shift sales |
| `addToCart()` / `changeQty()` / `clearCart()` | Mutate the current order and refresh dependent views |
| `holdOrder()` / `restoreHeldOrder()` | Store and restore a temporary order |
| `openModal()` / `closeModal()` | Shared dialog infrastructure |
| `openHelpModal()` | Displays the in-app screen guide and demo remarks |
| `openPaymentModal()` / `completePayment()` | Simulates payment and records a local receipt |
| `openReceipt()` | Displays and prints the local demo receipt |

## Preview interaction contract

| Input | Behavior |
|---|---|
| Fresh page load | Preview is hidden and unpinned |
| Mouse enters dock | Temporarily reveals the preview unless pinned |
| Mouse leaves dock | Hides after a short delay unless pinned or focused |
| Cart icon click/tap | Toggles preview when not pinned |
| Cart icon double-click | Toggles pin state |
| Floating pin icon | Pins and opens; clicking again unpins and collapses |
| Pin control in preview | Toggles the same pin state |
| Close control | Hides and unpins |
| Details action | Hides/unpins compact preview and opens full order drawer |
| Escape | Hides an unpinned preview |
| Page reload | Resets preview visibility to hidden regardless of earlier interaction |

The preview delegates `data-cart-action` actions to the same listener used by the full cart. This prevents separate quantity and removal logic from drifting.

## FlyonUI and styling

FlyonUI is compiled through Tailwind CSS v4 and Vite. Semantic classes used in the interface include `btn`, `btn-primary`, `btn-success`, `btn-outline`, `btn-circle`, `btn-ghost`, `card`, `badge`, and `input`. The app-specific CSS layer handles preview reveal transitions, card entrance, tooltips, keyboard focus, scrollbars, print layout, and reduced-motion preferences.
