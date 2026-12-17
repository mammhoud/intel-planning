/**
 * Project htmx binding.
 *
 * Uses the static htmx asset already shipped in this project
 * (`assets/static/js/htmx-config.js`) instead of the missing
 * `@fusion/modules/htmx` package. Initialises htmx so the existing
 * `hx-*` attributes and HTMX indicators work on the Astro-built pages.
 */

// htmx is provided globally by the static build. In strict TS we only
// talk to it through a loose interface so the module compiles without
// the missing @fusion source.
interface HtmxGlobalApi {
  extend: (name: string, fn: (api: { target: () => HTMLElement | null }) => void) => void;
  addEventListener: (event: string, handler: (...args: unknown[]) => void) => void;
  removeEventListener: (event: string, handler: (...args: unknown[]) => void) => void;
}

export function getHtmx(): HtmxGlobalApi | undefined {
  if (typeof window === 'undefined') return undefined;
  return (window as { htmx?: HtmxGlobalApi }).htmx;
}

/* ------------------------------------------------------------------ */
/* htmx global indicator — mirrors the branded skeleton overlay in    */
/* Layout.astro (`#htmx-global-indicator`) so swap requests surface a  */
/* visible loading cue instead of a silent pause.                     */
/* ------------------------------------------------------------------ */

function attachIndicatorInternal(): void {
  const htmx = getHtmx();
  if (!htmx) return;

  const indicator = document.getElementById('htmx-global-indicator');
  if (!indicator) return;

  htmx.extend('_HTMLExtend', (api) => {
    const show = () => {
      indicator.classList.remove('htmx-indicator-hidden');
      indicator.setAttribute('aria-hidden', 'false');
    };

    const hide = () => {
      indicator.classList.add('htmx-indicator-hidden');
      indicator.setAttribute('aria-hidden', 'true');
    };

    // Show during a request, hide once the last swap settles.
    api.target()?.classList.add('htmx-request');
    requestAnimationFrame(show);

    const settleOnce = () => {
      api.target()?.classList.remove('htmx-request');
      hide();
      htmx.removeEventListener('htmx:afterSettle', settleOnce);
    };

    htmx.addEventListener('htmx:afterSettle', settleOnce);
  });
}

attachIndicatorInternal();

/* ------------------------------------------------------------------ */
/* Public surface — kept identical to the previous @fusion binding so  */
/* existing imports in src/fusion/index.ts keep compiling.            */
/* ------------------------------------------------------------------ */

export type HtmxLike = HtmxGlobalApi;
export type HtmxConfig = unknown;
export type HtmxSwapDetail = unknown;

export function attachHtmx(): void {
  // htmx is attached globally by the static build. This is a no-op
  // here; the real init happens inside htmx-config.js.
}

export function isHtmxRequest(request: Request): boolean {
  return request.headers.get('HX-Request') === 'true';
}

export function isFragmentRequest(request: Request): boolean {
  return request.headers.get('HX-Request') === 'true';
}

export function onSwap(detail: { detail?: { target?: HTMLElement } }): void {
  // No-op: swap behaviour is handled by htmx + the skeleton bridge.
  // Kept for signature compatibility with previous @fusion consumers.
  void detail;
}
