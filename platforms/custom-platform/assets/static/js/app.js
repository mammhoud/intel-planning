/**
 * Custom Platforms — Django-side JavaScript entry point.
 * Bundled by webpack (webpack/structa-landing.config.js).
 * Consumed by django-webpack-loader via {% render_bundle 'landing' 'js' %}.
 *
 * What lives here
 * ---------------
 * The **reveal net**. The design system arms its hidden state with
 * `html.fusion-motion-ready` (added on `alpine:init` in pages/base.html) and
 * un-hides an element by adding `reveal-visible` — normally via Alpine's
 * `x-intersect`.
 *
 * That pairing strands content — left blurred at `opacity: 0` — whenever the
 * intersect never fires, which happens in four real cases on this road:
 *
 *   1. **HTMX swap.** `x-intersect` is bound only during Alpine's initial walk,
 *      so every fragment swapped in later never intersects. This is the common
 *      case: all `hx-get` regions.
 *   2. **Observer dead zone.** Alpine's observer uses a negative rootMargin, so
 *      an element resting flush against the viewport edge never fires.
 *   3. **Blocked CDN / CSP.** Alpine core boots (arming the gate) while
 *      `@alpinejs/intersect` never loads — the directive then no-ops silently.
 *   4. **Client-rendered DOM** inserted via `Alpine.initTree()` after the walk.
 *
 * There are two reveal contracts in the tree — `.reveal` → `reveal-visible`
 * (this design system) and `[data-fusion-reveal]` → `is-revealed` (fusion-js).
 * The net drives both.
 *
 * It is viewport-aware, so off-screen content keeps its scroll animation; only
 * on-screen elements are force-landed, plus one hard timer so nothing can stay
 * invisible indefinitely. It is dependency-free, idempotent, and a no-op under
 * `prefers-reduced-motion` (it lands everything at once instead).
 *
 * Mirrors `frontend/src/fusion/reveal-net.ts` on the Astro road.
 */

(function () {
  'use strict';

  var ARMED_CLASS = 'fusion-motion-ready';
  var VISIBLE_CLASS = 'reveal-visible';
  var SECOND_CONTRACT_CLASS = 'is-revealed';
  var REVEAL_SELECTOR = [
    '.reveal',
    '[data-fusion-reveal]',
    '.hero__eyebrow',
    '.hero__heading',
    '.hero__intro',
    '.hero__actions',
    '.hero__source-toggle',
  ].join(', ');

  /** In-view elements still hidden after this long are force-landed. */
  var GRACE_MS = 2500;
  /** Nothing may stay hidden past this, viewport or not. */
  var HARD_MS = 9000;
  var SCAN_DEBOUNCE_MS = 120;

  var bound = new WeakSet ? new WeakSet() : null;
  var observer = null;
  var mutations = null;
  var scanTimer = null;
  var started = false;

  function prefersReducedMotion() {
    return (
      typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    );
  }

  /** True once Alpine has armed the hidden state. */
  function isArmed() {
    return document.documentElement.classList.contains(ARMED_CLASS);
  }

  function isLanded(el) {
    return (
      el.classList.contains(VISIBLE_CLASS) || el.classList.contains(SECOND_CONTRACT_CLASS)
    );
  }

  /** Land an element — drives both reveal contracts. */
  function land(el) {
    el.classList.add(VISIBLE_CLASS);
    el.classList.add(SECOND_CONTRACT_CLASS);
    if (observer) observer.unobserve(el);
  }

  /** Is the element within (or near) the current viewport? */
  function inViewport(el, margin) {
    margin = margin === undefined ? 120 : margin;
    if (typeof el.getBoundingClientRect !== 'function') return true;
    var rect = el.getBoundingClientRect();
    var height = window.innerHeight || document.documentElement.clientHeight || 0;
    var width = window.innerWidth || document.documentElement.clientWidth || 0;
    if (!height || !width) return true;
    return (
      rect.bottom > -margin &&
      rect.top < height + margin &&
      rect.right > -margin &&
      rect.left < width + margin
    );
  }

  function revealAll() {
    var elements = document.querySelectorAll(REVEAL_SELECTOR);
    for (var i = 0; i < elements.length; i++) {
      if (!isLanded(elements[i])) land(elements[i]);
    }
  }

  /**
   * Bind every not-yet-bound reveal element.
   *
   * When the gate is not armed there is nothing to do: the CSS safety net
   * (`html:not(.fusion-motion-ready)`) already renders content visible.
   */
  function scan() {
    // Reduced motion, or no observer support → land everything immediately.
    if (prefersReducedMotion() || typeof IntersectionObserver === 'undefined') {
      revealAll();
      return;
    }

    if (!isArmed()) return;

    var elements = document.querySelectorAll(REVEAL_SELECTOR);
    for (var i = 0; i < elements.length; i++) {
      var el = elements[i];

      if (bound && bound.has(el)) continue;
      if (bound) bound.add(el);

      // Alpine beat us to it — nothing to observe.
      if (isLanded(el)) continue;

      // Initial pass: anything already on screen lands now, so a page that
      // never scrolls is never left blurred (the dead-zone case).
      if (inViewport(el)) {
        land(el);
        continue;
      }

      if (!observer) {
        observer = new IntersectionObserver(
          function (entries) {
            for (var j = 0; j < entries.length; j++) {
              if (!entries[j].isIntersecting) continue;
              land(entries[j].target);
            }
          },
          { threshold: 0.01, rootMargin: '0px 0px -40px' }
        );
      }
      observer.observe(el);
    }
  }

  function scheduleScan() {
    if (scanTimer !== null) window.clearTimeout(scanTimer);
    scanTimer = window.setTimeout(function () {
      scanTimer = null;
      scan();
    }, SCAN_DEBOUNCE_MS);
  }

  function init() {
    if (started) return;
    started = true;

    // 1. Bind what is already in the document.
    scan();

    // 2. Re-arm on Alpine boot (that is when the gate is armed).
    document.addEventListener('alpine:initialized', scheduleScan, { once: true });
    document.addEventListener('alpine:init', scheduleScan, { once: true });

    // 3. Re-arm after every HTMX swap — the failure mode that stranded
    //    injected fragments at opacity 0.
    document.addEventListener('htmx:afterSwap', scheduleScan);
    document.addEventListener('htmx:afterSettle', scheduleScan);
    document.addEventListener('htmx:load', scheduleScan);

    // 4. Watch for DOM inserted by anything else (Alpine.initTree, islands).
    if (typeof MutationObserver !== 'undefined' && document.body) {
      mutations = new MutationObserver(scheduleScan);
      mutations.observe(document.body, { childList: true, subtree: true });
    }

    window.addEventListener('load', scheduleScan, { once: true });

    // 5. Time-bounded guarantees. `grace` lands anything on screen that never
    //    fired; `hard` means no element can stay invisible indefinitely.
    window.setTimeout(function () {
      var elements = document.querySelectorAll(REVEAL_SELECTOR);
      for (var i = 0; i < elements.length; i++) {
        if (!isLanded(elements[i]) && inViewport(elements[i])) land(elements[i]);
      }
    }, GRACE_MS);

    window.setTimeout(function () {
      revealAll();
    }, HARD_MS);

    // 6. Viewport changes can leave a previously-offscreen element on screen
    //    without a scroll event (resize, orientation change, font swap).
    window.addEventListener('resize', scheduleScan, { passive: true });
    window.addEventListener('orientationchange', scheduleScan, { passive: true });
  }

  // Public surface — templates and E2E specs can force a re-scan after
  // injecting markup themselves.
  window.__fusionRevealNet = { scan: scan, revealAll: revealAll, init: init };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
