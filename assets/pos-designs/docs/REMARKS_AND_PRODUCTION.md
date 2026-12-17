# Remarks, Known Limits, and Production Checklist

## Current prototype remarks

1. **Browser storage only:** `localStorage` is scoped to one browser profile and origin. It is not a multi-register database, cloud backup, or synchronization service.
2. **Simulated payments:** Cash is a local calculation; Card and Wallet are method labels only. No payment credentials are collected and no money is transferred.
3. **Sample stock:** Inventory values are demo counters. They are decremented locally after a simulated sale and are not locked across sessions or devices.
4. **Barcode behavior:** Exact barcode/SKU matching is supported when scanner input reaches the search field as keyboard text. Vendor-specific scanning SDKs are not included.
5. **Taxes and discounts:** The configured rate and demo formula are examples. They must be replaced with jurisdiction-specific, server-authoritative business rules.
6. **Receipts:** The printable receipt is a prototype print layout, not a compliant electronic invoice or fiscal receipt.
7. **Frontend build:** Tailwind CSS v4 and FlyonUI are compiled through Vite. Use `npm run build` for deployable static assets; do not use a development CDN in production.
8. **Browser support:** Use a modern browser with JavaScript, localStorage, `structuredClone`, and CSS grid/flex support.

## Order preview remarks

- The panel reads from the same cart state as the main cart; it is not an independent draft.
- The current-order panel is hidden by default; the floating pin/cart dock is the only persistent access point.
- Pinning is session-only. It keeps the preview open while the page remains active, but every page reload starts collapsed. The pin state is excluded from persisted UI data.
- Hover is a mouse enhancement. Click/tap and the in-panel pin control provide alternatives for touch and keyboard-oriented operation.
- The floating panel is viewport-constrained and opens above the lower-right dock. Verify the final placement on target POS touch hardware, especially devices with unusual browser chrome or software keyboards.
- The CSS honors `prefers-reduced-motion`; transitions are deliberately short to avoid slowing cashier workflows.

## Production readiness checklist

### Platform and data

- [ ] Run the Vite production build so Tailwind and FlyonUI assets are compiled and tree-shaken.
- [ ] Add an authenticated API and tenant/branch/register scoping.
- [ ] Persist catalog, inventory, cart/order, held orders, customer, and receipt records server-side.
- [ ] Add optimistic concurrency or reservations for stock changes.
- [ ] Add idempotency keys and transactional order completion.
- [ ] Add server-side validation for prices, taxes, fees, discounts, and rounding.

### Payments and compliance

- [ ] Integrate a certified/approved payment provider or payment terminal.
- [ ] Keep card data outside this application unless using an explicitly approved PCI-compliant flow.
- [ ] Add payment status reconciliation, failure recovery, refunds, voids, and audit logs.
- [ ] Implement local tax and e-invoicing requirements for the deployment country.
- [ ] Add receipt numbering, store/branch identifiers, cashier identity, and reprint permissions.

### Roles, safety, and reliability

- [ ] Add role-based permissions for register settings, discounts, price overrides, refunds, voids, and held-order access.
- [ ] Add CSRF/session protections, CSP, secure cookies, input validation, and output encoding review.
- [ ] Add structured telemetry with privacy-aware logging.
- [ ] Add automated UI, pricing, permissions, and integration tests.
- [ ] Validate responsive layouts and accessibility on actual POS touch devices.

### Hardware and offline operation

- [ ] Test barcode scanners in the intended keyboard mode or integrate the vendor SDK.
- [ ] Connect receipt printers and cash drawers through a trusted local bridge or device service.
- [ ] Design offline queueing, conflict resolution, retries, reconciliation, and clear sync status before enabling offline sales.

## Suggested API boundaries

| Resource | Example responsibility |
|---|---|
| `GET /products` | Search, category, price and stock availability |
| `GET /registers/{id}/settings` | Register, tax and fulfillment configuration |
| `POST /orders` | Create or reserve an order; calculate totals authoritatively |
| `POST /orders/{id}/hold` | Persist a held order |
| `POST /orders/{id}/payments` | Create payment intent / terminal transaction |
| `POST /orders/{id}/complete` | Finalize sale and inventory movement idempotently |
| `GET /receipts/{id}` | Retrieve authoritative receipt |
| `POST /receipts/{id}/print-events` | Optional print audit event |

These paths are examples for planning; they are not implemented endpoints in this demo.
