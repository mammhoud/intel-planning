/**
 * Island: magnetic — the hero CTA that drifts toward the cursor (≤6px) and
 * snaps back on leave.
 *
 * Motion is a transform on the wrapper (`x-data="magnetic"` on a
 * `.btn-magnetic` span), so the button's own `:active` press-scale and
 * btn-chip arrow animation stay untouched. Tracked 1:1 while the pointer is
 * inside (`.btn-magnetic--tracking` kills the transition); on leave the CSS
 * spring re-engages for the snap-back. GPU-cheap: one layout read per
 * pointer-enter, transform-only updates after that.
 *
 * The Django road registers the same component inline in pages/base.html —
 * keep the two in sync when the math changes.
 */
export const magneticIsland = {
  name: 'magnetic',
  data: 'magnetic',
  description: 'Cursor-following hero CTA (progressively enhanced, reduced-motion aware).',
  emits: [],
  listens: [],
  register(Alpine) {
    Alpine.data('magnetic', () => ({
      mx: 0,
      my: 0,
      active: false,
      reduce: false,
      cx: 0,
      cy: 0,
      init() {
        this.reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      },
      center() {
        const r = this.$el.getBoundingClientRect();
        this.cx = r.left + r.width / 2;
        this.cy = r.top + r.height / 2;
      },
      track(e) {
        if (this.reduce) return;
        this.mx = Math.max(-6, Math.min(6, (e.clientX - this.cx) * 0.08));
        this.my = Math.max(-6, Math.min(6, (e.clientY - this.cy) * 0.08));
      },
      leave() {
        this.active = false;
        this.mx = 0;
        this.my = 0;
      },
    }));
  },
};
