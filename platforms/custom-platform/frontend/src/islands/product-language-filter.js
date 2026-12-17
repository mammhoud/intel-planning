/**
 * Island: product-language-filter — the language filter bar above the grid.
 *
 * Reads the distinct languages from the Redux products slice and dispatches
 * ``setLanguageFilter`` on chip click; ``selectProducts`` (the grid's own
 * source of truth) applies the filter, so the grid re-renders without any
 * page-local copy. SSR renders the chips with ``active=''`` (all languages);
 * once the store is bridged the component restores any previously selected
 * language and counts are computed from the store catalog.
 */
import { setLanguageFilter } from '../lib/store/productsSlice';

export const productLanguageFilterIsland = {
  name: 'product-language-filter',
  data: 'productLanguageFilter',
  description: 'Language chips that filter the catalog grid through the Redux slice.',
  emits: [],
  listens: [],
  register(Alpine) {
    Alpine.data('productLanguageFilter', (config) => () => ({
      languages: Array.isArray(config && config.languages) ? config.languages : [],
      active: (config && config.active) || '',
      counts: {},
      unsub: null,

      init() {
        // Restore any previously selected language from the store (SPA nav)
        // so the chips never desync from the grid the visitor actually sees.
        const store = window.__reduxStore;
        const state = store && typeof store.getState === 'function' ? store.getState() : null;
        if (state && state.products && state.products.languageFilter) {
          this.active = state.products.languageFilter;
        }
        this.refreshCounts();
        if (store && typeof store.subscribe === 'function') {
          this.unsub = store.subscribe(() => {
            this.refreshCounts();
            const latest = store.getState();
            if (latest && latest.products && latest.products.languageFilter !== this.active) {
              this.active = latest.products.languageFilter;
            }
          });
        }
      },

      destroy() {
        if (this.unsub) this.unsub();
        this.unsub = null;
      },

      refreshCounts() {
        const store = window.__reduxStore;
        const state = store && typeof store.getState === 'function' ? store.getState() : null;
        const catalog = (state && state.products && state.products.catalog) || [];
        if (!catalog.length) return;
        const counts = { '': catalog.length };
        for (const product of catalog) {
          const code = String(product.language || 'en');
          counts[code] = (counts[code] || 0) + 1;
        }
        this.counts = counts;
      },

      select(code) {
        this.active = code;
        const store = window.__reduxStore;
        if (store && typeof store.dispatch === 'function') {
          store.dispatch(setLanguageFilter(code));
        }
      },
    }));
  },
};
