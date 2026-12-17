/**
 * Keep `x-show` reveals working in a document that never gets frames.
 *
 * Alpine's `x-show` touches the DOM directly only on its FIRST toggle. Every
 * later toggle is routed through `Element.prototype._x_toggleAndCascadeWithTransitions`,
 * which schedules `show()` / `hide()` on the next animation frame and defers
 * the leave step behind microtasks and timers. A document that reports
 * `document.hidden` — a background tab, or an occluded/collapsed webview such
 * as the desktop preview panel — receives no frames and heavily throttled
 * timers, so the scheduled reveal never runs: the panel keeps its inline
 * `display: none` (and `_x_isShown === false`) while its bound state says
 * `open === true`.
 *
 * That is why exactly the `x-transition` panels looked dead (nav dropdown,
 * user menu, mobile menu, language switchers) while `x-bind:class`, `x-text`
 * and `x-show` without a transition kept updating — only the frame-driven path
 * is starved.
 *
 * This patches that one seam: while the document is hidden, the pending state
 * is applied immediately; whenever the page is visible, Alpine's real
 * transitions run untouched.
 *
 * Install once, before `Alpine.start()`.
 */
export function installHiddenShowFallback(): void {
  if (typeof window === 'undefined') return;
  const w = window as Window & { __fusionShowFallback?: boolean };
  if (w.__fusionShowFallback || !window.Element) return;
  w.__fusionShowFallback = true;

  type ToggleFn = (el: Element, value: boolean, show: () => void, hide: () => void) => void;

  // Capture an implementation that is ALREADY on the prototype before
  // redefining it. Alpine assigns this property when its module evaluates, so
  // install order decides who sees whom:
  //   • installed first (Django road)  → the property is still undefined, the
  //     `set` trap below captures Alpine's function when it loads;
  //   • installed after Alpine (Astro road, where this runs inside
  //     `setup(Alpine)` from `@astrojs/alpinejs`) → the plain data property is
  //     replaced by accessors WITHOUT the setter ever firing, so reading it up
  //     front is the only way to keep Alpine's real toggle (and therefore its
  //     transitions and `_x_hideChildren` cascade) instead of silently dropping
  //     it and forcing every later toggle down the synchronous path.
  const existing = (window.Element.prototype as unknown as Record<string, unknown>)
    ._x_toggleAndCascadeWithTransitions;
  let inner: ToggleFn | null = typeof existing === 'function' ? (existing as ToggleFn) : null;

  // The property is read at call time, so a getter lets us wrap Alpine's
  // implementation no matter which order the two scripts load in: Alpine
  // assigns the real function (`set`), callers get our wrapper (`get`).
  Object.defineProperty(window.Element.prototype, '_x_toggleAndCascadeWithTransitions', {
    configurable: true,
    get(): ToggleFn {
      return function (this: Element, el: Element, value: boolean, show: () => void, hide: () => void) {
        if (document.hidden || !inner) {
          if (value) show();
          else hide();
          return;
        }
        inner.call(this, el, value, show, hide);
      };
    },
    set(fn: ToggleFn) {
      inner = fn;
    },
  });
}
