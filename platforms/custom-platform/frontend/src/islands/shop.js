/**
 * Island: shop — the ecomm storefront island (pages/shop.astro).
 *
 * The catalog grid is SSR'd from the page API (``shop_items`` — the same
 * flattening /apis/shop/ returns), so the static HTML matches the Django road.
 * The island owns the per-user state: it hydrates the cart panel from
 * /apis/shop/ once Alpine starts, wires the SSR cards' Add-to-cart buttons
 * (``[data-shop-add]``) to the JSON cart API, and posts mutations to
 * /apis/ecomm/cart/ + /apis/ecomm/checkout/. These hit the SAME Cart rows the
 * server-rendered /components/ecomm/ views mutate, so both roads always agree.
 *
 * Event contract (see the island registry / docs/islands.md):
 *   emits   fusion:cart-changed  — after a JSON cart mutation, so the cart
 *                                  badge and the other road re-sync.
 *   listens fusion:cart-changed  — a server-rendered cart page or badge moved
 *                                  the cart → reload the island's state.
 *   listens fusion:navigated     — fragment navigation landed; reload from
 *                                  /apis/shop/ so totals match the new region.
 */
import { checkoutCart, mutateCart } from '../lib/api';
import { browserEndpoint, fallbackSiteName } from '../lib/site';

export const CART_CHANGED_EVENT = 'fusion:cart-changed';
export const NAVIGATED_EVENT = 'fusion:navigated';

export const shopIsland = {
  name: 'shop',
  data: 'shopIsland',
  description: 'Cart panel + SSR catalog wiring hydrated from /apis/shop/.',
  emits: [CART_CHANGED_EVENT],
  listens: [CART_CHANGED_EVENT, NAVIGATED_EVENT],
  register(Alpine) {
    const apiBase = browserEndpoint('').replace(/\/$/, '');
    const loadShop = async (island) => {
      try {
        const res = await fetch(`${apiBase}/apis/shop/`, {
          credentials: 'include',
          headers: { Accept: 'application/json' },
        });
        if (!res.ok) throw new Error(`shop ${res.status}`);
        const data = await res.json();
        island.items = data.items ?? [];
        island.cart = data.cart ?? island.cart;
      } catch {
        island.error = 'The catalog is temporarily unreachable. Try again shortly.';
      }
    };

    Alpine.data('shopIsland', () => ({
      items: [],
      cart: { count: 0, total: '0.00', currency: 'USD', lines: [] },
      busy: null,
      message: '',
      error: '',
      email: '',
      checkingOut: false,
      lastOrder: null,
      /** The cart panel mounts only after the first /apis/shop/ load. */
      ready: false,
      onCartChanged: null,
      onNavigated: null,
      onAddClick: null,

      async init() {
        await loadShop(this);
        // Cart state is loaded — mount the panel (the static HTML ships
        // without one, so the two roads agree until this point).
        this.ready = true;
        // Another road (server-rendered cart page, badge fragment) moved the
        // cart — re-sync so the island never shows stale totals.
        this.onCartChanged = (event) => {
          const detail = event.detail || {};
          if (typeof detail.count === 'number' && detail.count !== this.cart.count) {
            loadShop(this);
          }
        };
        document.body.addEventListener(CART_CHANGED_EVENT, this.onCartChanged);
        // Fragment navigation replaced the content region — the cart state may
        // have changed server-side (e.g. the shop page rendered a badge).
        this.onNavigated = () => loadShop(this);
        document.body.addEventListener(NAVIGATED_EVENT, this.onNavigated);
        // The SSR catalog cards ship without Alpine bindings — route their
        // Add-to-cart buttons through the JSON cart API (the fetched items
        // carry the titles the mutation messages use).
        this.onAddClick = (event) => {
          const target = event.target;
          const button =
            target instanceof Element ? target.closest('[data-shop-add]') : null;
          if (!button || this.busy) return;
          event.preventDefault();
          const id = Number(button.getAttribute('data-product-id'));
          const item = this.items.find((entry) => entry.id === id);
          if (item) this.mutate('add', item);
        };
        document.body.addEventListener('click', this.onAddClick);
      },

      destroy() {
        if (this.onCartChanged) {
          document.body.removeEventListener(CART_CHANGED_EVENT, this.onCartChanged);
          this.onCartChanged = null;
        }
        if (this.onNavigated) {
          document.body.removeEventListener(NAVIGATED_EVENT, this.onNavigated);
          this.onNavigated = null;
        }
        if (this.onAddClick) {
          document.body.removeEventListener('click', this.onAddClick);
          this.onAddClick = null;
        }
      },

      async mutate(action, item, quantity = 1) {
        const courseId = item?.course_id ?? null;
        this.busy = item?.id ?? null;
        this.error = '';
        try {
          const payload = await mutateCart(action, item?.id, quantity, apiBase, courseId ?? undefined);
          this.cart = payload.cart;
          this.message =
            action === 'remove'
              ? `Removed “${item.title}”.`
              : action === 'set'
                ? `Updated “${item.title}”.`
                : `“${item.title}” is in your cart.`;
          document.body.dispatchEvent(
            new CustomEvent(CART_CHANGED_EVENT, { detail: { count: this.cart.count }, bubbles: true })
          );
        } catch (err) {
          this.error = err instanceof Error ? err.message : 'Cart update failed.';
        } finally {
          this.busy = null;
        }
      },

      async checkout() {
        if (!this.cart.count) return;
        this.checkingOut = true;
        this.error = '';
        try {
          const payload = await checkoutCart(this.email, apiBase);
          this.cart = payload.cart;
          this.lastOrder = payload.order ?? null;
          const paid = payload.order?.status === 'paid';
          this.message = payload.order
            ? `Order #${payload.order.id} captured — ${paid ? 'payment received' : 'payment pending'}. Confirmation goes to ${payload.order.email || fallbackSiteName}.`
            : 'Order captured.';
          document.body.dispatchEvent(
            new CustomEvent(CART_CHANGED_EVENT, { detail: { count: this.cart.count }, bubbles: true })
          );
        } catch (err) {
          this.error = err instanceof Error ? err.message : 'Checkout failed.';
        } finally {
          this.checkingOut = false;
        }
      },
    }));
  },
};
