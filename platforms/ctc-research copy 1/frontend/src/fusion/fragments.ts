/**
 * Fragments binding — structa.
 *
 * Hydrates `[data-fusion-fragment]` nodes on load. HTMX LiveFragments
 * keep using their own swap path; this covers plain fetch-driven
 * fragments (SSG shells, islands) from the project-local module.
 */

function loadFragmentFromProject(target: Element, href: string): Promise<void> {
  return fetch(href, { cache: 'no-store' })
    .then((response) => {
      if (!response.ok) {
        console.warn(`[fusion] fragment fetch failed for ${href}`, response.status);
        return Promise.reject(new Error(`fragment fetch failed: ${href}`));
      }
      return response.text();
    })
    .then((html) => {
      target.innerHTML = html;
    })
    .catch((error) => {
      console.warn(`[fusion] fragment load error for ${href}:`, error);
    });
}

export interface FragmentOptions {
  target?: Element | null;
  href?: string;
  swap?: 'innerHTML' | 'outerHTML';
  event?: string;
  selector?: string;
}

export async function loadFragment(options: FragmentOptions): Promise<void> {
  const target = options.target ?? document.body;
  const href = options.href ?? target.getAttribute('data-href') ?? '';

  if (!href) return;

  await loadFragmentFromProject(target, href);

  // Mirror the project's existing HTMX swap contract where possible.
  const swap = options.swap ?? 'innerHTML';
  if (swap === 'outerHTML' && options.selector) {
    const wrapper = target.querySelector<Element>(options.selector);
    if (wrapper) {
      wrapper.outerHTML = target.innerHTML;
    }
  }

  // Re-run any inline behaviour bound to the updated fragment (e.g. Alpine
  // components, GSAP hooks, theme-dependent classes).
  const evt = new CustomEvent('fusion:fragmentLoaded', { detail: { target, href } });
  target.dispatchEvent(evt);
}

export async function refreshFragments(root: ParentNode = document): Promise<string[]> {
  const fragments = root.querySelectorAll<HTMLElement>('[data-fusion-fragment]');
  const loaded: string[] = [];

  for (const fragment of fragments) {
    const href = fragment.getAttribute('data-href') ?? '';
    if (!href) continue;

    await loadFragmentFromProject(fragment, href);
    loaded.push(href);
  }

  return loaded;
}

export async function hydrateFragments(root: ParentNode = document): Promise<string[]> {
  return refreshFragments(root);
}

let hydrated = false;

export function initFusionFragments(): void {
  if (hydrated) return;
  // Script runs at end of body — DOM is ready; still guard for safety.
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => void hydrateFragments());
  } else {
    void hydrateFragments();
  }

  hydrated = true;
}
