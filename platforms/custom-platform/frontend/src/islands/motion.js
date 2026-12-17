/**
 * Document-level motion helpers (not islands — no Alpine binding).
 *
 * Staggered-cascade cleanup: each grid card carries an inline `--reveal-i`
 * (its cascade index). Once its reveal transition lands, drop the delay so
 * card hovers are never delayed by the cascade. Mirrors the listener in the
 * Django base.html, so both render roads share one motion behavior.
 */
export function initStaggerCleanup() {
  document.addEventListener(
    'transitionend',
    (e) => {
      const el = e.target;
      if (
        el &&
        el.style &&
        el.style.getPropertyValue('--reveal-i') &&
        e.propertyName === 'opacity'
      ) {
        el.style.transitionDelay = '0ms';
      }
    },
    true
  );
}
