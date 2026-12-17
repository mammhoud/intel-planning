/**
 * Fragments binding — structa.
 *
 * Hydrates `[data-fusion-fragment]` nodes whose attribute carries a fragment
 * ENDPOINT. HTMX LiveFragments keep using their own swap path; this covers
 * plain fetch-driven fragments (SSG shells, islands) from the shared module.
 *
 * One attribute, two conventions — django-fusion stamps
 * `data-fusion-fragment` with the fragment *name* (`pages.fragments.page`,
 * `brand`, …) as an identity marker on each fragment root, while the shared
 * loader documents the same attribute as the endpoint *URL* it should fetch.
 * A name is not a URL: fetching it resolves against the current path, so a
 * marker on `/shop/` requested `/shop/shop` and 404'd on every backend-owned
 * page (Astro road only — the Django road never runs this bundle).
 *
 * The guard below resolves the ambiguity by shape: root-relative paths and
 * absolute URLs are endpoints and get hydrated; anything else is a marker and
 * is left alone. Nothing in this project ships a name-only marker that expects
 * a fetch, so this is purely the difference between a request and a stray 404.
 */
import { loadFragment } from '@fusion/modules/fragments';

/** Endpoint-shaped: `/fragment/pages/x/`, or an absolute http(s) URL. */
const ENDPOINT_RE = /^(?:\/(?!\/)|https?:\/\/)/;

/** Does this `data-fusion-fragment` value name an endpoint to fetch? */
export function isFragmentEndpoint(value: string | null | undefined): boolean {
  return typeof value === 'string' && ENDPOINT_RE.test(value);
}

/** The endpoint-bearing nodes under `root`, skipping identity markers. */
function fragmentEndpoints(root: ParentNode): HTMLElement[] {
  return Array.from(root.querySelectorAll<HTMLElement>('[data-fusion-fragment]')).filter(
    (node) => isFragmentEndpoint(node.dataset.fusionFragment),
  );
}

let hydrated = false;

export async function hydrateFragments(root: ParentNode = document): Promise<string[]> {
  hydrated = true;
  return Promise.all(
    fragmentEndpoints(root).map((node) =>
      loadFragment(node.dataset.fusionFragment as string, {
        target: node,
        loadingEl: node,
      }),
    ),
  );
}

export function initFusionFragments(): void {
  if (hydrated) return;
  // Script runs at end of body — DOM is ready; still guard for safety.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => void hydrateFragments());
  } else {
    void hydrateFragments();
  }
}

export { loadFragment };
export type { FragmentOptions } from '@fusion/modules/fragments';