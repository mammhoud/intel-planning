/**
 * productGrid — the client half of the `<ProductGrid />` render contract.
 *
 * The component ships the catalog server-rendered (`productGridMarkup`) and
 * hands this function the slug key of that exact catalog. The grid only
 * re-renders when the Redux catalog resolves to a *different* key, so:
 *
 *   - a page whose store catalog matches the SSR catalog is left untouched
 *     (no flash, no lost reveal state, no layout jump), and
 *   - a store that has not hydrated yet never wipes the server-rendered grid
 *     with the empty state — an empty catalog is only rendered once the slice
 *     reports `loaded`.
 */
import { productGridMarkup, productSlugKey } from './product-markup';
import { selectProducts, selectProductsLoaded, type Product } from './store/productsSlice';
import { store } from './store/init';

export interface ProductGridConfig {
  /** Slug key of the catalog rendered by the server. */
  ssrKey?: string;
  /** Product rendered elsewhere on the page and therefore excluded here. */
  excludeSlug?: string;
}

export function productGrid(config: ProductGridConfig = {}) {
  const excludeSlug = String(config.excludeSlug ?? '');

  return {
    /** Slug key currently in the DOM. */
    key: String(config.ssrKey ?? ''),
    unsubscribe: null as null | (() => void),

    catalog(): Product[] {
      const items = selectProducts(store.getState());
      return excludeSlug ? items.filter((item) => item.slug !== excludeSlug) : items;
    },

    hydrated(): boolean {
      return selectProductsLoaded(store.getState());
    },

    render(products: Product[]): void {
      // `$el` is an Alpine magic property, so it exists on the evaluated
      // component without being declared on this object.
      const root = (this as unknown as { $el: HTMLElement }).$el;
      const target = root.querySelector<HTMLElement>('[data-product-grid-target]');
      if (!target) return;

      const empty = root.querySelector<HTMLTemplateElement>('template[data-product-grid-empty]');
      target.innerHTML = products.length
        ? productGridMarkup(products)
        : (empty?.innerHTML ?? '');

      this.key = productSlugKey(products);
    },

    sync(): void {
      // Wait for hydration: an unloaded store says nothing about the catalog.
      if (!this.hydrated()) return;
      const products = this.catalog();
      if (productSlugKey(products) === this.key) return;
      this.render(products);
    },

    init(): void {
      this.sync();
      this.unsubscribe = store.subscribe(() => this.sync());
    },

    destroy(): void {
      this.unsubscribe?.();
      this.unsubscribe = null;
    },
  };
}
