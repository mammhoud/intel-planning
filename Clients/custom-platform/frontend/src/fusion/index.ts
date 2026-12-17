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
import { initFusionScroll } from './scroll';
import { initFusionFragments } from './fragments';
import { initFusionMotion } from './motion';
import { initFusionNav } from './nav';
import { initRevealNet, revealAll, scan } from './reveal-net';

export * from './theme';
export * from './scroll';
export * from './fragments';
export * from './sse';
export * from './htmx';
export * from './nav';
export * from './motion';
export * from './reveal-net';

let initialized = false;

/** Initialize page-level fusion behaviors (idempotent). */
export function initFusion(): void {
  if (initialized) return;
  initialized = true;
  // The reveal net starts FIRST: it is the guarantee that no reveal element is
  // stranded at `opacity: 0`, including anything the modules below inject or
  // that HTMX swaps in later.
  initRevealNet();
  initFusionScroll();
  initFusionFragments();
  // HTMX navigation: after a content-region swap, sync title / active nav /
  // canonical URL / scroll and emit fusion:navigated. No-op when htmx is not
  // loaded on this page (plain navigations keep working).
  initFusionNav();
  // Lazy GSAP — only loads when [data-gsap] hooks exist on the page.
  void initFusionMotion();
}

// Script runs at the end of <body> — DOM is ready.
initFusion();

// Expose for E2E/debugging: proves the fusion bundle executed on the page, and
// lets templates, HTMX handlers and E2E specs force a reveal re-scan after
// injecting markup themselves.
declare global {
  interface Window {
    __FUSION__?: boolean;
    __fusionRevealNet?: { scan: () => void; revealAll: () => void };
  }
}
window.__FUSION__ = true;
window.__fusionRevealNet = { scan, revealAll };
