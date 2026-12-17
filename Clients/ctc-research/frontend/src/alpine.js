/**
 * Alpine.js entrypoint for the project.
 *
 * `@astrojs/alpinejs` calls the default export with the Alpine instance before
 * `Alpine.start()`. Registering the plugins and stores here (rather than at
 * module top level) is what makes `x-collapse`, `x-intersect`, and the
 * `$store` bindings available on the first directive pass.
 */
import collapse from '@alpinejs/collapse';
import intersect from '@alpinejs/intersect';

// Project-local store setup.
import { selectProducts, selectProductsLoaded, selectSelectedProduct } from './lib/store/productsSlice';
import { selectConfig } from './lib/store/configSlice';
import { selectSiteTheme } from './lib/store/siteSlice';
import { selectPage } from './lib/store/pageSlice';
import { selectToasts, addToast } from './lib/store/toastSlice';

// Project-local Alpine components (declared as globals below so `x-data`
// expressions such as `eventCheckout({...})` resolve on first evaluation).
import { eventCheckout } from './lib/event-checkout';
import { eventIndex } from './lib/event-index';
import { profileEvents } from './lib/profile-events';
import { productGrid } from './lib/product-grid';
import { chatBubble } from './lib/chat';

// Project-local fusion bindings.
import { theme } from './fusion/theme';
import { hydrateFragments } from './fusion/fragments';
import { initScrollReveal, initSmoothAnchors } from './fusion/scroll';
import { attachHtmx } from './fusion/htmx';
import { initFusionMotion } from './fusion/motion';

/**
 * Initialize Alpine and everything that depends on it.
 *
 * The store/component globals must exist before Alpine evaluates `x-data`;
 * the DOM helpers run once, after Alpine has initialized the tree.
 */
export default function setupAlpine(Alpine) {
  Alpine.plugin(collapse);
  Alpine.plugin(intersect);

  // Expose a small product selector surface for the project's Alpine product
  // grid component so it can re-render from the store without the missing
  // @fusion packages.
  window.selectProducts = selectProducts;
  window.selectProductsLoaded = selectProductsLoaded;
  window.selectSelectedProduct = selectSelectedProduct;

  // Event registration + index components: `x-data="eventCheckout(...)"` on the
  // event page and `x-data="eventIndex(...)"` on the events index.
  window.eventCheckout = eventCheckout;
  window.eventIndex = eventIndex;
  window.profileEvents = profileEvents;
  window.productGrid = productGrid;
  window.chatBubble = chatBubble;

  // Expose store selector helpers in the global window so the project's
  // existing inline handlers keep working.
  window.__selectConfig = selectConfig;
  window.__selectSiteTheme = selectSiteTheme;
  window.__selectPage = selectPage;
  window.__selectToasts = selectToasts;
  window.__addToast = addToast;

  Alpine.store('site', {
    theme: selectSiteTheme({ site: undefined }),
    setTheme(name) {
      theme.set(name);
    },
    toggle() {
      const next = theme.name === 'light' ? 'dark' : 'light';
      theme.set(next);
    },
  });

  Alpine.store('toast', {
    items: selectToasts({ toast: undefined }),
    show(message, variant = 'info') {
      const id = Math.random().toString(36).slice(2);
      addToast({ id, message, kind: variant === 'warning' ? 'info' : variant });
    },
    dismiss() {
      // handled by the project toast slice directly.
    },
  });

  const initDom = () => {
    initSmoothAnchors(80);
    initScrollReveal('[data-reveal]');
    hydrateFragments();
    initFusionMotion();
    attachHtmx();
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDom, { once: true });
  } else {
    initDom();
  }

  // The global reveal contract: once Alpine has booted its directives the
  // server-rendered content is safe to show, so the hydrate skeleton can go.
  const endHydration = () => document.body?.classList.remove('is-hydrating');
  document.addEventListener('alpine:initialized', endHydration, { once: true });
  window.setTimeout(endHydration, 2500);
}
