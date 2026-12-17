/**
 * Reveal-net regression tests.
 *
 * These exercise the *behaviour* the fix promises, with a hand-rolled DOM
 * double so the test runs without a browser or jsdom:
 *
 *   - HTMX-injected fragment: an armed gate plus an element whose observer
 *     never fires must still land (`reveal-visible`).
 *   - Dead-zone element already on screen: lands on the first scan.
 *   - Reduced motion: everything lands immediately, gate or not.
 *   - No IntersectionObserver: everything lands immediately.
 *   - Disarmed gate: the net stays out of the way (the CSS net owns that
 *     case) and binds nothing.
 *   - Both contracts: `[data-fusion-reveal]` gets `is-revealed` too.
 *
 * The Django-road IIFE (`assets/static/js/app.js`) is the implementation under
 * test, because it is dependency-free and mirrors
 * `frontend/src/fusion/reveal-net.ts` one-for-one.
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const APP_JS = resolve(HERE, '../../assets/static/js/app.js');
const SOURCE = readFileSync(APP_JS, 'utf8');

/** Minimal element double with the surface the net touches. */
function makeElement({ top = 0, classes = [] } = {}) {
  const set = new Set(classes);
  return {
    classList: {
      contains: (c) => set.has(c),
      add: (...cs) => cs.forEach((c) => set.add(c)),
      remove: (...cs) => cs.forEach((c) => set.delete(c)),
      _set: set,
    },
    getBoundingClientRect: () => ({ top, bottom: top + 100, left: 0, right: 100 }),
    style: {},
  };
}

/**
 * Install a DOM double, load the net, and return handles for assertions.
 *
 * `armed` controls whether `html.fusion-motion-ready` is present (i.e. whether
 * Alpine booted); `observe` decides whether the fake IntersectionObserver ever
 * reports an intersection.
 */
function loadNet({ elements, armed = true, observe = false, reduced = false, withObserver = true }) {
  const listeners = new Map();
  const timers = [];

  const html = makeElement({ classes: armed ? ['fusion-motion-ready'] : [] });
  const documentDouble = {
    readyState: 'complete',
    documentElement: html,
    body: { nodeType: 1 },
    addEventListener: (type, fn) => {
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    },
    querySelectorAll: () => elements,
  };

  let observerInstances = 0;
  let observed = 0;
  class FakeIntersectionObserver {
    constructor(cb, options) {
      observerInstances += 1;
      this.cb = cb;
      this.options = options;
    }
    observe(el) {
      observed += 1;
      if (observe) this.cb([{ isIntersecting: true, target: el }], this);
    }
    unobserve() {}
    disconnect() {}
  }

  const windowDouble = {
    matchMedia: () => ({ matches: reduced }),
    addEventListener: () => {},
    setTimeout: (fn, ms) => {
      timers.push({ fn, ms });
      return timers.length;
    },
    clearTimeout: () => {},
    innerHeight: 900,
    innerWidth: 1280,
  };

  const globals = {
    window: windowDouble,
    document: documentDouble,
    IntersectionObserver: withObserver ? FakeIntersectionObserver : undefined,
    MutationObserver: undefined,
  };

  const run = new Function(
    'window',
    'document',
    'IntersectionObserver',
    'MutationObserver',
    SOURCE,
  );
  run(globals.window, globals.document, globals.IntersectionObserver, globals.MutationObserver);

  return {
    api: windowDouble.__fusionRevealNet,
    html,
    listeners,
    timers,
    counts: () => ({ observerInstances, observed }),
    fire: (type) => (listeners.get(type) || []).forEach((fn) => fn({})),
  };
}

test('armed gate + element the observer never fires on is landed on scan', () => {
  const card = makeElement({ classes: ['card', 'reveal'] });
  const env = loadNet({ elements: [card], armed: true, observe: false });

  // The net's own initial scan must have landed the on-screen element.
  assert.ok(
    card.classList.contains('reveal-visible'),
    'an on-screen armed reveal must be landed by the first scan',
  );
  assert.ok(env.api, 'the net exposes window.__fusionRevealNet');
});

test('off-screen element is observed, not force-landed', () => {
  // top far below the 900px viewport → outside the 120px margin.
  const card = makeElement({ top: 5000, classes: ['card', 'reveal'] });
  const env = loadNet({ elements: [card], armed: true, observe: false });

  assert.equal(
    card.classList.contains('reveal-visible'),
    false,
    'off-screen content keeps its scroll animation (not force-landed)',
  );
  assert.equal(env.counts().observed, 1, 'the element is handed to the observer');
});

test('HTMX swap re-scan lands injected fragments', () => {
  const first = makeElement({ classes: ['reveal'] });
  const elements = [first];
  const env = loadNet({ elements, armed: true, observe: false });

  // Simulate a fragment swapped in after Alpine booted.
  const injected = makeElement({ classes: ['reveal'] });
  elements.push(injected);
  env.fire('htmx:afterSwap');

  // `scheduleScan` debounces through window.setTimeout — flush it.
  const pending = env.timers.splice(0, env.timers.length);
  pending.forEach((t) => t.fn());

  assert.ok(
    injected.classList.contains('reveal-visible'),
    'a fragment injected after Alpine boot must be landed on htmx:afterSwap',
  );
});

test('both reveal contracts are driven', () => {
  const fusion = makeElement({ classes: ['reveal'] });
  const legacy = Object.assign(makeElement(), { _attrs: { 'data-fusion-reveal': '' } });
  // A bare [data-fusion-reveal] element carries no `.reveal` class.
  const env = loadNet({ elements: [fusion, Object.assign(legacy, {})], armed: true, observe: false });

  assert.ok(fusion.classList.contains('reveal-visible'));
  assert.ok(legacy.classList.contains('is-revealed'), 'fusion-js contract is honoured');
  assert.ok(env.api);
});

test('reduced motion lands everything immediately', () => {
  const card = makeElement({ top: 9000, classes: ['reveal'] });
  loadNet({ elements: [card], armed: true, reduced: true });
  assert.ok(
    card.classList.contains('reveal-visible'),
    'prefers-reduced-motion must land content without waiting for an observer',
  );
});

test('no IntersectionObserver lands everything immediately', () => {
  const card = makeElement({ top: 9000, classes: ['reveal'] });
  loadNet({ elements: [card], armed: true, withObserver: false });
  assert.ok(card.classList.contains('reveal-visible'));
});

test('disarmed gate binds nothing (CSS net owns that case)', () => {
  const card = makeElement({ classes: ['reveal'] });
  const env = loadNet({ elements: [card], armed: false, observe: false });

  assert.equal(
    card.classList.contains('reveal-visible'),
    false,
    'with the gate unarmed the hidden state never applies, so the net stays out',
  );
  assert.equal(env.counts().observerInstances, 0, 'no observer is constructed');
});

test('the hard timer is registered so nothing can stay hidden forever', () => {
  const env = loadNet({ elements: [makeElement({ classes: ['reveal'] })], armed: true });
  const delays = env.timers.map((t) => t.ms);
  assert.ok(delays.includes(2500), 'grace timer is scheduled');
  assert.ok(delays.includes(9000), 'hard timer is scheduled');
});
