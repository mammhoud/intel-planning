/**
 * Reveal net — guarantees every armed reveal element completes.
 *
 * The problem this solves
 * -----------------------
 * The design system arms its hidden state with `html.fusion-motion-ready`
 * (added on `alpine:init`) and un-hides an element by adding `reveal-visible`
 * — normally via Alpine's `x-intersect`. That pairing strands content, leaving
 * it blurred at `opacity: 0` forever, in four real situations:
 *
 *  1. **HTMX swap.** `x-intersect` is only bound during the initial Alpine
 *     walk, so a fragment swapped in afterwards never intersects. This is the
 *     common case: every `hx-get` region on the page.
 *  2. **Observer dead zone.** The observer's `rootMargin: -40px` means an
 *     element that stops flush against the viewport edge never fires.
 *  3. **Blocked/slow plugin.** Alpine core boots (so the gate is armed) while
 *     `@alpinejs/intersect` never loads — behind a blocked CDN, an ad-blocker
 *     or a CSP that drops the plugin script. Directives no-op silently.
 *  4. **Alpine-driven DOM.** `Alpine.initTree()` on client-rendered templates
 *     inserts reveal elements after the walk.
 *
 * There are also two reveal contracts in the tree — `.reveal` → `reveal-visible`
 * (this design system) and `[data-fusion-reveal]` → `is-revealed`
 * (fusion-js). The net drives both, so a component authored against either
 * contract still lands.
 *
 * Design constraints
 * ------------------
 * - **Viewport-aware**, so off-screen content keeps its scroll animation; the
 *   net only force-lands what is already on screen (plus one final hard net so
 *   nothing is ever permanently invisible).
 * - **Idempotent** — bound elements are tracked, scans are debounced.
 * - **Reduced-motion / no-observer safe** — reveals everything immediately.
 * - **Dependency-free** — runs before/without Alpine and before/without HTMX.
 */

const ARMED_CLASS = 'fusion-motion-ready';
const VISIBLE_CLASS = 'reveal-visible';
const SECOND_CONTRACT_CLASS = 'is-revealed';

/** Every element the net is responsible for landing. */
export const REVEAL_SELECTOR = [
  '.reveal',
  '[data-fusion-reveal]',
  '.hero__eyebrow',
  '.hero__heading',
  '.hero__intro',
  '.hero__actions',
  '.hero__source-toggle',
].join(', ');

/** In-view elements still hidden after this long are force-landed. */
const GRACE_MS = 2500;
/** Nothing may stay hidden past this, viewport or not. */
const HARD_MS = 9000;
/** MutationObserver debounce. */
const SCAN_DEBOUNCE_MS = 120;

export interface RevealNetHandle {
  scan(): void;
  revealAll(): void;
  stop(): void;
}

const bound = new WeakSet<Element>();
let observer: IntersectionObserver | null = null;
let mutations: MutationObserver | null = null;
let scanTimer: number | null = null;
let graceTimer: number | null = null;
let hardTimer: number | null = null;
let started = false;

function prefersReducedMotion(): boolean {
  return (
    typeof window !== 'undefined' &&
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  );
}

/** True once Alpine has armed the hidden state. */
function isArmed(): boolean {
  return (
    typeof document !== 'undefined' &&
    document.documentElement.classList.contains(ARMED_CLASS)
  );
}

/** Land an element — drives both reveal contracts. */
export function land(el: Element): void {
  el.classList.add(VISIBLE_CLASS);
  el.classList.add(SECOND_CONTRACT_CLASS);
}

function isLanded(el: Element): boolean {
  return (
    el.classList.contains(VISIBLE_CLASS) || el.classList.contains(SECOND_CONTRACT_CLASS)
  );
}

/** Is the element within (or near) the current viewport? */
export function inViewport(el: Element, margin = 120): boolean {
  if (typeof window === 'undefined' || typeof el.getBoundingClientRect !== 'function') {
    return true;
  }
  const rect = el.getBoundingClientRect();
  const height = window.innerHeight || document.documentElement.clientHeight || 0;
  const width = window.innerWidth || document.documentElement.clientWidth || 0;
  if (!height || !width) return true;
  return (
    rect.bottom > -margin &&
    rect.top < height + margin &&
    rect.right > -margin &&
    rect.left < width + margin
  );
}

export function revealAll(): void {
  if (typeof document === 'undefined') return;
  document.querySelectorAll(REVEAL_SELECTOR).forEach((el) => {
    if (!isLanded(el)) land(el);
  });
}

/**
 * Bind every not-yet-bound reveal element.
 *
 * When the gate is *not* armed there is nothing to do: the CSS safety net
 * already renders content visible, and binding an observer would be busywork.
 */
export function scan(): void {
  if (typeof document === 'undefined') return;

  // Reduced motion, or no observer support → land everything, immediately.
  if (prefersReducedMotion() || typeof IntersectionObserver === 'undefined') {
    revealAll();
    return;
  }

  if (!isArmed()) return;

  const elements = document.querySelectorAll(REVEAL_SELECTOR);
  elements.forEach((el) => {
    if (bound.has(el)) return;
    bound.add(el);

    // Already landed (Alpine beat us to it) — nothing to observe.
    if (isLanded(el)) return;

    // Initial pass: anything already on screen lands now, so a page that never
    // scrolls is never left blurred (the dead-zone case).
    if (inViewport(el)) {
      land(el);
      return;
    }

    if (!observer && typeof IntersectionObserver !== 'undefined') {
      observer = new IntersectionObserver(
        (entries) => {
          for (const entry of entries) {
            if (!entry.isIntersecting) continue;
            land(entry.target);
            observer?.unobserve(entry.target);
          }
        },
        { threshold: 0.01, rootMargin: '0px 0px -40px' },
      );
    }
    observer?.observe(el);
  });
}

function scheduleScan(): void {
  if (typeof window === 'undefined') return;
  if (scanTimer !== null) window.clearTimeout(scanTimer);
  scanTimer = window.setTimeout(() => {
    scanTimer = null;
    scan();
  }, SCAN_DEBOUNCE_MS);
}

/**
 * Start the net. Safe to call more than once — later calls are no-ops.
 */
export function initRevealNet(): RevealNetHandle {
  if (typeof document === 'undefined') {
    return { scan, revealAll, stop: () => undefined };
  }
  if (started) return { scan, revealAll, stop };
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

  if (typeof window !== 'undefined') {
    window.addEventListener('load', scheduleScan, { once: true });
  }

  // 5. Time-bounded guarantees. `grace` lands anything on screen that never
  //    fired; `hard` means no element can stay invisible indefinitely.
  if (typeof window !== 'undefined') {
    graceTimer = window.setTimeout(() => {
      document.querySelectorAll(REVEAL_SELECTOR).forEach((el) => {
        if (!isLanded(el) && inViewport(el)) land(el);
      });
    }, GRACE_MS);

    hardTimer = window.setTimeout(() => {
      document.querySelectorAll(REVEAL_SELECTOR).forEach((el) => {
        if (!isLanded(el)) land(el);
      });
    }, HARD_MS);
  }

  // 6. Viewport changes can leave a previously-offscreen element on screen
  //    without a scroll event (resize, orientation change, font swap).
  if (typeof window !== 'undefined') {
    window.addEventListener('resize', scheduleScan, { passive: true });
    window.addEventListener('orientationchange', scheduleScan, { passive: true });
  }

  return { scan, revealAll, stop } as RevealNetHandle;
}

function stop(): void {
  observer?.disconnect();
  observer = null;
  mutations?.disconnect();
  mutations = null;
  if (typeof window !== 'undefined') {
    if (scanTimer !== null) window.clearTimeout(scanTimer);
    if (graceTimer !== null) window.clearTimeout(graceTimer);
    if (hardTimer !== null) window.clearTimeout(hardTimer);
  }
  scanTimer = graceTimer = hardTimer = null;
  started = false;
}
