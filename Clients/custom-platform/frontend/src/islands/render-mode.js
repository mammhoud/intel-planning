/**
 * Island: render-mode — the road-switching client component behind
 * `<RenderModeSwitch route=... />`.
 *
 * Reads the Redux config slice (`config.renderMode`, hydrated from the
 * /apis/assets/ manifest by Layout.astro and bridged into Redux by
 * lib/store/init.ts) and renders the region on one of the two roads:
 *
 *   - `fusion-render` → HTML road: htmx.ajax() to the server-rendered
 *     fragment (HX-Request contract, global indicator, data-fragment-fallback).
 *   - `data-api`      → data road: fetch(renderMode.content.data) JSON and
 *     render the payload client-side as a structured document.
 *
 * Registered before Alpine.start() so `x-data="renderModeSwitch({…})"` works
 * on every page; the per-instance config (endpoints) is passed by the Astro
 * component.
 */
export const renderModeIsland = {
  name: 'render-mode',
  data: 'renderModeSwitch',
  description: 'Switches the content region between the HTML fragment road and the JSON data road.',
  emits: [],
  listens: [],
  register(Alpine) {
    Alpine.data('renderModeSwitch', (config) => () => ({
      road: 'pending',
      endpoint: '',

      init() {
        const renderMode =
          (window.__reduxStore && window.__reduxStore.getState().config.renderMode) || null;
        const mode = (renderMode && renderMode.mode) || null;
        const dataPointer = config.dataEndpoint || (renderMode && renderMode.content && renderMode.content.data) || '';

        if (mode === 'data-api') {
          this.road = 'data';
          this.endpoint = dataPointer;
          this.$nextTick(() => this.loadDataRoad());
        } else if (mode === 'fusion-render' || config.hasBackend) {
          this.road = 'html';
          this.endpoint = config.htmlEndpoint;
          this.$nextTick(() => this.loadHtmlRoad());
        } else {
          this.road = 'static';
        }
      },

      /** HTML road — server-rendered fragment through htmx (indicator + fallback). */
      loadHtmlRoad() {
        const target = this.$el.querySelector('[data-road-target="html"]');
        if (!target) return;
        const htmxApi = window.htmx;
        if (!htmxApi || typeof htmxApi.ajax !== 'function') {
          this.showFallback();
          return;
        }
        htmxApi
          .ajax('GET', this.endpoint, { target, swap: 'innerHTML' })
          .catch(() => this.showFallback());
      },

      /** Data road — fetch the JSON page API and render it client-side. */
      async loadDataRoad() {
        const target = this.$el.querySelector('[data-road-target="data"]');
        if (!target) return;
        if (!this.endpoint) {
          this.showFallback();
          return;
        }
        try {
          const res = await fetch(this.endpoint, { headers: { Accept: 'application/json' } });
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          const page = await res.json();
          target.innerHTML = this.renderDataRoad(page);
          if (window.Alpine && typeof window.Alpine.initTree === 'function') {
            window.Alpine.initTree(target);
          }
        } catch {
          this.showFallback();
        }
      },

      /** Swap the quiet fallback note into the ACTIVE road's target. */
      showFallback() {
        // `road` is exactly 'html' or 'data' when this runs (never 'pending' or
        // 'static'), so this always selects the visible target — the html target
        // must not win just because it comes first in the DOM.
        const target = this.$el.querySelector(`[data-road-target="${this.road}"]`);
        if (!target) return;
        const fallback = this.$el.querySelector('template[data-fragment-fallback]');
        if (fallback) target.innerHTML = fallback.innerHTML;
      },

      /** Structured client-side rendering of the JSON page payload. */
      renderDataRoad(page) {
        const esc = (value) =>
          String(value ?? '').replace(
            /[&<>"']/g,
            (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]
          );
        const hero = (page && page.hero) || {};
        const cta = (page && page.cta) || {};
        const stats = Array.isArray(page && page.stats) ? page.stats : [];
        const features = Array.isArray(page && page.features) ? page.features : [];
        const products = Array.isArray(page && page.products) ? page.products : [];
        // Single learning teaser — one quiet link card into /learning/ (mirrors
        // the Django road partial, never duplicated by the static home).
        const teaser = (page && page.learning_teaser) || null;
        const button = (c) =>
          c && c.href
            ? `<a href="${esc(c.href)}" class="${c.style === 'secondary' ? 'btn-secondary' : 'btn-primary'}">${esc(c.label)}</a>`
            : '';
        const heroButtons = [hero.primary_cta, hero.secondary_cta]
          .map(button)
          .filter(Boolean)
          .join('');
        const parts = [];

        parts.push('<div class="road-data">');

        if (hero.badge || hero.title || hero.subtitle) {
          parts.push('<header class="road-data__hero">');
          if (hero.badge) parts.push(`<p class="tag-marker mb-4">${esc(hero.badge)}</p>`);
          parts.push(
            `<h3 class="font-display text-3xl font-bold tracking-tight text-op-ink md:text-4xl">${esc(hero.title || (page && page.title) || '')}</h3>`
          );
          if (hero.subtitle) parts.push(`<p class="mt-3 max-w-2xl text-op-muted">${esc(hero.subtitle)}</p>`);
          if (heroButtons) parts.push(`<div class="mt-6 flex flex-wrap gap-3">${heroButtons}</div>`);
          parts.push('</header>');
        }

        if (stats.length) {
          parts.push('<div class="mt-10 grid grid-cols-2 gap-4 md:grid-cols-4">');
          stats.forEach((stat) => {
            const value = esc(stat.value);
            const suffix = stat.suffix ? `<span class="text-op-link">${esc(stat.suffix)}</span>` : '';
            parts.push(
              `<div class="card p-5 text-center"><p class="font-display text-3xl font-bold text-op-ink">${value}${suffix}</p>` +
                `<p class="mt-1 text-xs uppercase tracking-wider text-op-muted">${esc(stat.label)}</p></div>`
            );
          });
          parts.push('</div>');
        }

        if (features.length) {
          parts.push('<div class="mt-10 grid grid-cols-1 gap-4 md:grid-cols-2">');
          features.forEach((feature) => {
            parts.push(
              `<div class="card group p-5"><h4 class="font-display text-[1.05rem] font-semibold text-op-ink">${esc(feature.title)}</h4>` +
                `<p class="mt-2 text-sm leading-relaxed text-op-muted">${esc(feature.description)}</p></div>`
            );
          });
          parts.push('</div>');
        }

        if (products.length) {
          parts.push('<div class="mt-10 grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">');
          products.forEach((product) => {
            parts.push(
              `<a href="${esc(product.href) || `/products/${esc(product.slug || '')}/`}" class="card group flex flex-col gap-2 p-5">` +
                `<h4 class="font-display text-[1.05rem] font-semibold text-op-ink transition-colors group-hover:text-op-link">${esc(product.title)}</h4>` +
                `<p class="text-sm leading-relaxed text-op-muted">${esc(product.tagline || product.excerpt || '')}</p>` +
                `<span class="mt-auto pt-2 font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link">View product &rarr;</span></a>`
            );
          });
          parts.push('</div>');
        }

        if (teaser && teaser.href) {
          parts.push(
            `<a href="${esc(teaser.href)}" class="card mt-10 flex items-center justify-between gap-4 p-5 transition-colors hover:border-op-link/40">` +
              `<span class="min-w-0">` +
              (teaser.kicker
                ? `<span class="block font-mono text-[0.65rem] uppercase tracking-[0.14em] text-op-muted">${esc(teaser.kicker)}</span>`
                : '') +
              `<span class="mt-1 block font-display text-[1.05rem] font-semibold text-op-ink">${esc(teaser.title || '')}</span>` +
              `</span>` +
              (teaser.cta
                ? `<span class="flex-none font-mono text-[0.7rem] uppercase tracking-[0.14em] text-op-link">${esc(teaser.cta)} &rarr;</span>`
                : '') +
              `</a>`
          );
        }

        if (page && page.body) {
          // Trusted backend rich text (same trust level as the HTMX fragment).
          parts.push(`<div class="road-data__body mt-10">${page.body}</div>`);
        }

        if (cta.title) {
          const ctaButtons = [cta.primary_cta, cta.secondary_cta].map(button).filter(Boolean).join('');
          parts.push(
            `<div class="card mt-10 flex flex-col items-center gap-4 p-8 text-center">` +
              `<h3 class="font-display text-2xl font-bold text-op-ink">${esc(cta.title)}</h3>` +
              (cta.subtitle ? `<p class="max-w-xl text-op-muted">${esc(cta.subtitle)}</p>` : '') +
              (ctaButtons ? `<div class="flex flex-wrap gap-3">${ctaButtons}</div>` : '') +
              `</div>`
          );
        }

        parts.push('</div>');
        return parts.join('');
      },
    }));
  },
};
