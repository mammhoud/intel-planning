# Demo Data Model

The browser state is serialized under the localStorage key `structa-pos-demo-v2`. It is a prototype state model, not a recommended final database schema. Preview visibility is presentation state, not order data; it always starts collapsed after a fresh page load.

## Main fields

| Field | Shape | Meaning |
|---|---|---|
| `products` | Array of product objects | Demo catalog and current sample stock |
| `cart` | Array of `{ productId, qty }` | Current order line references and quantities |
| `heldOrders` | Array of order snapshots | Temporarily held order state |
| `receipts` | Array of receipt snapshots | Completed demo transactions |
| `category` | String | Active catalog category |
| `tab` | String | Active product tab |
| `query` | String | Product search text |
| `showFavorites` | Boolean | Favorites-only catalog mode |
| `inStockOnly` | Boolean | Exclude zero-stock items |
| `onSaleOnly` | Boolean | Show sale-priced items only |
| `layout` | `grid` or `list` | Product display mode |
| `orderType` | `dine-in`, `takeaway`, `delivery` | Current order fulfillment type |
| `discount` | `{ type, value }` | Fixed-amount or percentage discount |
| `note`, `customer`, `table` | String | Current order metadata |
| `previewPinned` | Boolean | Current-page UI state only; always resets to `false` after reload and is saved as `false` in localStorage |
| `settings` | Object | Store label, cashier, currency, tax rate, delivery fee |

## Product fields

A sample product contains an `id`, `name`, `category`, `price`, `sku`, `barcode`, `emoji`, `stock`, and optional merchandising flags such as `popular`, `bestseller`, `isNew`, `favorite`, and `salePrice`.

The displayed price is `salePrice` when present, otherwise `price`. Inventory is reduced only after simulated payment confirmation.

## Held order snapshot

A held order records an ID and timestamp plus a copy of cart rows, discount, note, customer, order type, table, and a total snapshot. When restored, the application rehydrates those values into the current session. A production implementation must decide whether prices and promotions are frozen at hold time or recalculated when restored.

## Receipt snapshot

A receipt captures line item names, SKUs, quantities, unit prices and line totals, along with subtotal, discount, tax, delivery, grand total, payment method, amount received, change, customer, note, order type, store, currency and cashier labels.

## Production data integrity remarks

- Use stable database IDs, not client-trusted product prices.
- Recalculate totals on the server and return a signed/authoritative order total.
- Use transactional stock reservation and decrement logic to avoid overselling.
- Use idempotency keys for payment/order submission.
- Store an immutable transaction and audit record for completed sales, voids, and refunds.
- Apply authorization and discount limits server-side.
