/**
 * Alpine entrypoint — registered via @astrojs/alpinejs in astro.config.mjs.
 *
 * The integration injects `setup(Alpine)` (calling this module's default
 * export) before `Alpine.start()`, so this file must NOT call Alpine.start()
 * itself — that double-initializes Alpine and logs a warning.
 *
 * This is now a thin aggregator; every component lives in src/islands/ behind
 * the island registry (see src/islands/index.ts and docs/islands.md):
 *
 *   render-mode             renderModeSwitch         — HTML road / data road
 *   product-grid            productGrid              — catalog from Redux
 *   product-language-filter productLanguageFilter    — language chips
 *   shop                    shopIsland               — storefront + cart
 *   magnetic                magnetic                 — hero CTA cursor spring
 *
 * Plugins (installed here so x-* directives work everywhere):
 *   - @alpinejs/intersect — `x-intersect` scroll reveals (hero, cards, stats)
 *   - @alpinejs/collapse  — `x-collapse` accordions (FAQ, pricing, Accordion)
 *
 * Without the entrypoint only core Alpine loads and every `x-intersect`
 * directive silently no-ops — reveal elements stay at `opacity: 0` forever.
 */
import intersect from '@alpinejs/intersect';
import collapse from '@alpinejs/collapse';
import { registerAll } from './islands';
import { installHiddenShowFallback } from './fusion/hidden-show';

export default (Alpine) => {
  // Must run before Alpine.start(): `x-show` + `x-transition` reveals are
  // frame-driven, and a hidden document (background tab, occluded webview)
  // never gets a frame, which leaves every dropdown stuck at display:none —
  // see src/fusion/hidden-show.ts. The Django road installs the same shim in
  // apps/pages/templates/pages/base.html, before the Alpine CDN scripts.
  installHiddenShowFallback();
  Alpine.plugin(intersect);
  Alpine.plugin(collapse);
  registerAll(Alpine);
};
