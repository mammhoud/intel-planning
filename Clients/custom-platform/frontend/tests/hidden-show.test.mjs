/**
 * `x-show` hidden-document fallback — the toggle-seam regression.
 *
 * Alpine routes every toggle after the first through
 * `Element.prototype._x_toggleAndCascadeWithTransitions`, whose reveal is
 * scheduled on a requestAnimationFrame. `installHiddenShowFallback` wraps that
 * one seam so a frame-starved (hidden) document applies the state immediately.
 *
 * The regression this file guards: on the Astro road the installer runs inside
 * `setup(Alpine)`, AFTER Alpine's module has already assigned its own
 * implementation as a plain data property. Replacing that data property with
 * get/set accessors never fires the setter, so an installer that only captures
 * the implementation through `set` ends up with `inner === null` — Alpine's
 * real toggle is dropped and every later toggle takes the synchronous path
 * (transitions + `_x_hideChildren` silently disabled). The installer must read
 * the pre-existing implementation before redefining the property.
 *
 * Both load orders are covered, mirroring the two roads.
 *
 * Run:  npm test
 */
import { test, beforeEach } from 'node:test';
import assert from 'node:assert/strict';

const { installHiddenShowFallback } = await import('../src/fusion/hidden-show.ts');

const SEAM = '_x_toggleAndCascadeWithTransitions';

function freshDom({ alpineFirst }) {
  // Minimal DOM surface the installer touches.
  const proto = {};
  let calls = [];
  const alpineToggle = function (el, value, show, hide) {
    calls.push(value);
  };
  if (alpineFirst) proto[SEAM] = alpineToggle;

  globalThis.window = globalThis;
  globalThis.window.Element = class Element {};
  Object.setPrototypeOf(globalThis.window.Element.prototype, proto);
  globalThis.document = { hidden: false };
  delete globalThis.window.__fusionShowFallback;
  // `proto` sits above the fake Element's own prototype, exactly like
  // Element.prototype holds Alpine's assignment in the browser.
  Object.defineProperty(globalThis.window.Element.prototype, SEAM, {
    configurable: true,
    writable: true,
    value: alpineFirst ? alpineToggle : undefined,
  });

  return { calls, alpineToggle, assign: (fn) => { globalThis.window.Element.prototype[SEAM] = fn; } };
}

function readSeam() {
  return globalThis.window.Element.prototype[SEAM];
}

beforeEach(() => {
  delete globalThis.window;
  delete globalThis.document;
});

test('install before Alpine: the setter captures Alpine, visible documents keep transitions', () => {
  const dom = freshDom({ alpineFirst: false });
  installHiddenShowFallback();
  dom.assign(dom.alpineToggle); // Alpine loads afterwards and assigns the seam.

  const wrapper = readSeam();
  let shown = 0;
  wrapper({}, true, () => { shown += 1; }, () => {});
  assert.deepEqual(dom.calls, [true], 'Alpine implementation must receive the toggle');
  assert.equal(shown, 0, 'visible document must not short-circuit the show callback');
});

test('install AFTER Alpine (Astro road): the pre-existing implementation is preserved', () => {
  const dom = freshDom({ alpineFirst: true });
  installHiddenShowFallback(); // replaces the data property with accessors
  const wrapper = readSeam();

  let shown = 0;
  let hidden = 0;
  wrapper({}, true, () => { shown += 1; }, () => { hidden += 1; });

  assert.deepEqual(
    dom.calls,
    [true],
    "Alpine's own toggle must still run after the fallback wraps it (was dropped before the fix)",
  );
  assert.equal(shown, 0, 'visible document delegates the reveal to Alpine, not to the fallback');
  assert.equal(hidden, 0);
});

test('hidden document applies the pending state immediately on either load order', () => {
  for (const alpineFirst of [false, true]) {
    const dom = freshDom({ alpineFirst });
    installHiddenShowFallback();
    if (!alpineFirst) dom.assign(dom.alpineToggle);

    globalThis.document.hidden = true;
    const wrapper = readSeam();
    let shown = 0;
    let hidden = 0;
    wrapper({}, true, () => { shown += 1; }, () => { hidden += 1; });
    assert.equal(shown, 1, `show() must run synchronously (alpineFirst=${alpineFirst})`);
    assert.equal(hidden, 0);

    wrapper({}, false, () => { shown += 1; }, () => { hidden += 1; });
    assert.equal(hidden, 1, 'hide() must run synchronously when the document is hidden');
    assert.deepEqual(dom.calls, [], 'a frame-starved document must not reach the frame-driven path');
  }
});

test('the installer is idempotent', () => {
  const dom = freshDom({ alpineFirst: true });
  installHiddenShowFallback();
  const wrapper = readSeam();
  wrapper({}, true, () => {}, () => {});
  assert.deepEqual(dom.calls, [true]);

  installHiddenShowFallback(); // must not wrap the seam a second time
  const afterSecond = readSeam();
  afterSecond({}, false, () => {}, () => {});
  assert.deepEqual(
    dom.calls,
    [true, false],
    'a second install must not double-wrap the seam (one toggle → one Alpine call)',
  );
});
