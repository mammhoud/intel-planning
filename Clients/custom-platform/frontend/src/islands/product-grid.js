/**
 * Island: product-grid — the client component behind `<ProductGrid />`.
 *
 * Reads the Redux products slice (`selectProducts`) as the single source of
 * truth for the catalog and re-renders the grid whenever the store changes.
 * The SSR-rendered grid is left untouched while the store catalog matches it
 * (keyed by slug order), so there is no reveal flash on mount.
 */
import { productGridMarkup, productSlugKey } from '../lib/product-markup';
import {
  selectProducts,
  selectProductsLoaded,
  setProducts,
  setLanguageFilter,
} from '../lib/store/productsSlice';

export const productGridIsland = {
  name: 'product-grid',
  data: 'productGrid',
  description: 'Re-renders the catalog grid from the Redux products slice.',
  emits: [],
  listens: [],
  register(Alpine) {
    Alpine.data('productGrid', (config) => () => ({
      lastKey: (config && config.ssrKey) || '',
      unsub: null,

      init() {
        // Seed the Redux products slice from the multilingual snippet catalog
        // when the page bridged one (products page). init.ts bridges the
        // English-only ProductPage cards; the snippet catalog carries the
        // per-language rows that make the language filter real. Filtering here
        // matches the SSR render (default 'en'), so no reveal flash on mount.
        const store = window.__reduxStore;
        if (store && typeof store.dispatch === 'function') {
          const catalog = config && config.catalog;
          if (Array.isArray(catalog) && catalog.length) {
            store.dispatch(setProducts(catalog));
            store.dispatch(setLanguageFilter((config && config.filter) || ''));
          }
        }
        this.renderGrid();
        this.unsub =
          store && typeof store.subscribe === 'function'
            ? store.subscribe(() => this.renderGrid())
            : null;
      },

      destroy() {
        if (this.unsub) this.unsub();
        this.unsub = null;
      },

      /** Re-render the grid from the store only when the catalog changed. */
      renderGrid() {
        const store = window.__reduxStore;
        const state = store && typeof store.getState === 'function' ? store.getState() : null;
        // The store was never bridged (no pageData.products / hydration failure) —
        // keep the server-rendered grid as-is instead of wiping it with the note.
        if (!state || !selectProductsLoaded(state)) return;
        const catalog = selectProducts(state);
        const exclude = (config && config.excludeSlug) || '';
        const visible = exclude
          ? catalog.filter((p) => String(p.slug || '') !== String(exclude))
          : catalog;
        const key = productSlugKey(visible);
        if (key === this.lastKey) return;
        this.lastKey = key;

        const target = this.$el.querySelector('[data-product-grid-target]');
        if (!target) return;
        const empty = this.$el.querySelector('template[data-product-grid-empty]');
        if (!visible.length) {
          target.innerHTML = empty ? empty.innerHTML : '';
          return;
        }
        target.innerHTML = productGridMarkup(visible);
        if (window.Alpine && typeof window.Alpine.initTree === 'function') {
          window.Alpine.initTree(target);
        }
      },
    }));
  },
};
