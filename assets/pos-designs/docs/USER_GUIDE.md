# Structa POS · Cashier User Guide

This guide describes the visible POS screen and the normal cashier workflow. The app uses sample data and browser-only persistence.

## Product workspace

Use the search field for product names, SKUs, or barcodes. A USB/Bluetooth scanner that types into the focused field can be used as a keyboard wedge. Press Enter after scanning to attempt an exact SKU or barcode match.

Use the desktop category rail or mobile category chips to narrow the catalog. Product tabs show Popular, Best Sellers, New, and Offers. The layout control switches between grid and list. Product cards show a product icon, SKU, category, price, stock quantity, and offer status. Select a card to add one unit; select the star to toggle a favorite.

## Current order: hidden until requested

The right-side desktop cart column and the fixed mobile cart bar have been removed. The order panel is **closed by default** on every new page load. A small floating dock in the lower-right corner provides two ways to reveal it:

- **Cart icon:** click/tap to toggle the compact order preview. Hovering over the dock also reveals it temporarily on mouse/trackpad devices.
- **Pin icon beside the cart:** click to open and pin the preview. Click it again to unpin and collapse.
- **Double-click the cart icon:** pin/unpin the preview.
- **Pin icon in the preview header:** pin/unpin without double-clicking.
- **Close icon:** close the preview and clear its pinned state.

The preview contains product lines, quantities, order type, customer/table indicators, notes, subtotal, discount, tax, delivery fee, and total. Hold and Checkout are available as quick actions. **Details** opens the full current-order drawer, which contains customer and note editing, item controls, discount, hold, and checkout actions.

Pinning is a current-page preference only. Reloading the app always starts with the order panel hidden. Closing the preview or drawer never clears the cart.

## Order details and pricing

Each order line supports quantity increase/decrease and removal. Customer and note actions capture optional details. Dine-in orders show a table label.

The sample total is calculated by adding effective product prices multiplied by quantities, subtracting the fixed or percentage discount (limited to the subtotal), adding a delivery fee for Delivery orders, and calculating tax on the discounted subtotal plus delivery fee.

The demo uses the tax rate and delivery fee stored in Register Settings. These are not legal or accounting rules; production pricing must be defined and validated on the server.

## Held orders

Hold an order when the cashier needs to temporarily move to another customer. A held order stores its current item rows, order type, customer, note, discount, table, and computed total. It is saved in the browser. Restore it from Held Orders or delete it when no longer needed.

## Payment and receipt

Checkout is a local simulation. Cash mode validates that the received amount covers the amount due and displays change. Card and Wallet modes record a simulated method selection only. On confirmation, the demo stores a receipt, decrements sample inventory, clears the current cart, and opens the receipt view.

Print Receipt invokes the browser print dialog. The resulting page is marked as a demo receipt and is not a tax invoice.

## Register Settings

Settings let the reviewer change the store label, cashier label, currency, tax rate, and delivery fee. Reset Demo Data restores the default sample products and clears local demo state. Avoid using valuable or real transaction data in this prototype.

## Shortcuts

| Key | Result |
|---|---|
| `/` | Focus product search |
| `Ctrl/Cmd + Enter` | Open checkout on wide screens; open the full order drawer on smaller screens |
| `Esc` | Close active dialog/drawer and hide an unpinned preview |
| Double-click floating cart | Pin/unpin the compact order preview |
