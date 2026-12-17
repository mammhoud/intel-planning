/**
 * Fusion bundle entry — structa.
 *
 * Aggregates the modular fusion-js bindings for this project and kicks
 * off the page-level behaviors (scroll reveal, smooth anchors, fragment
 * hydration). Individual modules remain importable for tree-shaking:
 *
 * ```ts
 * import { createSSEClient } from '../fusion/sse';
 * import { hydrateFragments } from '../fusion/fragments';
 * ```
 */
import { initScrollReveal, initSmoothAnchors } from './scroll';
import { initFusionFragments } from './fragments';
import { initFusionMotion } from './motion';
import { initNavMotion, initPageLoaderMotion } from './nav-motion';

export * from './theme';
export * from './scroll';
export * from './fragments';
export * from './sse';
export * from './htmx';
export * from './motion';
export * from './nav-motion';

let initialized = false;

/** Initialize page-level fusion behaviors (idempotent). */
export function initFusion(): void {
  if (initialized) return;
  initialized = true;

  // Branded first-paint loader (PageLoader.astro owns the markup).
  initPageLoaderMotion();

  // Scroll + anchor behaviour from the project scroll module.
  initSmoothAnchors(80);

  // Nav / dropdown / mobile-drawer motion.
  initNavMotion();
  initScrollReveal('[data-reveal]');

  initFusionFragments();
  // Lazy GSAP — only loads when [data-gsap] hooks exist on the page.
  void initFusionMotion();
}

// Script runs at the end of <body> — DOM is ready.
initFusion();

// Expose for E2E/debugging: proves the fusion bundle executed on the page.
declare global {
  interface Window {
    __FUSION__?: boolean;
  }
}
window.__FUSION__ = true;

// HTMX swaps can add revealable content after the initial observer scan.
// Re-bind the shared scroll behaviour once the new HTML has settled.
document.addEventListener('htmx:afterSettle', () => {
  initScrollReveal('[data-reveal]');
  initSmoothAnchors(80);
});
