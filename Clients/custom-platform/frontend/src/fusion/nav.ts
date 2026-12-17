/**
 * Navigation binding — structa.
 *
 * Thin project wrapper over `@fusion/modules/nav` (fusion-js): the shared,
 * framework-agnostic HTMX navigation runtime. Pages render the attributes at
 * build time from the backend fragment contract (`/apis/fragments/` — see
 * `cachedFragmentRoutes()` in src/lib/api.ts); this module installs the
 * post-swap behavior with this site's defaults.
 *
 *   - target  → #page-region (the shell's content region; same id on the
 *               Django road, see backend/apps/pages/templates/pages/base.html)
 *   - swap    → innerHTML
 *   - pushUrl → the canonical page path (the fragment endpoint answers with
 *               HX-Push-Url, so the address bar never shows /fragment/…)
 *
 * After a swap the runtime updates the document title, the active nav state,
 * the canonical URL and the scroll position, then emits `fusion:navigated`
 * so islands (shop, product grid) can re-sync.
 */
import {
  HTMX_NAV_DEFAULTS,
  htmxNavAttributes,
  isFragmentNavigable,
  installHtmxNavigation,
  fragmentPath,
  fragmentSlug,
} from '@fusion/modules/nav';
import type { HtmxNavOptions } from '@fusion/modules/nav';
import { fallbackSiteName } from '@/lib/site';

declare global {
  interface Window {
    __FUSION_SITE_NAME?: string;
    __FUSION_FRAGMENT_TARGET?: string;
  }
}

/** Install the post-swap navigation runtime (idempotent per document). */
export function initFusionNav(options: Partial<HtmxNavOptions> = {}): () => void {
  const globalSite =
    typeof window === 'undefined' ? undefined : window.__FUSION_SITE_NAME;
  const globalTarget =
    typeof window === 'undefined' ? undefined : window.__FUSION_FRAGMENT_TARGET;
  return installHtmxNavigation({
    siteName: globalSite || fallbackSiteName,
    ...(globalTarget ? { target: globalTarget } : {}),
    ...options,
  });
}

export {
  HTMX_NAV_DEFAULTS,
  fragmentPath,
  fragmentSlug,
  htmxNavAttributes,
  installHtmxNavigation,
  isFragmentNavigable,
};
export type { HtmxNavOptions };
