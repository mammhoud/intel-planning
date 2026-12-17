import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import mdx from '@astrojs/mdx';
import { fileURLToPath } from 'node:url';
import { readFileSync, existsSync } from 'node:fs';

import alpinejs from '@astrojs/alpinejs';

// ── Dependency-free .env loader ─────────────────────────────────────────────
// Shell env wins, then .env.local, then .env (see .env.example).
const __env = {};
for (const __f of ['.env.local', '.env']) {
  if (!existsSync(__f)) continue;
  for (const __line of readFileSync(__f, 'utf8').split('\n')) {
    const __m = /^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$/.exec(__line);
    if (__m && !(__m[1] in __env)) __env[__m[1]] = __m[2].replace(/^['"]|['"]$/g, '');
  }
}
const envVal = (key, fallback) => process.env[key] ?? __env[key] ?? fallback;

/** Dev server port (default 3002). */
const PORT = Number(envVal('PORT', 3002));
/** Canonical site URL (SEO/sitemap). */
const siteUrl = envVal('PUBLIC_SITE_URL', 'https://custom-platform-research.com');

// ── Local API proxy ─────────────────────────────────────────────────────────
// Browser-side calls (/apis/events/, registrations, forms) are same-origin in
// production, where the reverse proxy routes /apis to Django. The Astro dev
// and preview servers have no such proxy — they answered /apis/* with 404, so
// the Events page search failed with "Request failed (404)". Forward the API
// tree to the local backend instead. `make dev` passes PUBLIC_BUILD_API_URL;
// anything non-local (a public build URL) falls back to this site's backend.
const apiTarget = (() => {
  const candidate = (envVal('DEV_API_TARGET', envVal('PUBLIC_BUILD_API_URL', '')) || '').trim();
  return /^https?:\/\/(127\.0\.0\.1|localhost|\[::1\])(:\d+)?\/?$/.test(candidate)
    ? candidate.replace(/\/$/, '')
    : 'http://127.0.0.1:5071';
})();
// Django also owns /static (webpack bundles, fonts) and /media in dev, and the
// shared reverse proxy in production routes them the same way. Without these
// the served page referenced bundles the Astro server answered with 404, so
// hydration never ran.
const apiProxy = {
  '/apis': { target: apiTarget, changeOrigin: true },
  '/api': { target: apiTarget, changeOrigin: true },
  '/static': { target: apiTarget, changeOrigin: true },
  '/media': { target: apiTarget, changeOrigin: true },
  // Django owns the allauth account surface (/accounts/login/, /signup/,
  // /password/reset/, /email/, …). Production's reverse proxy routes them
  // there; without this the header's account links 404 on the dev server.
  '/accounts': { target: apiTarget, changeOrigin: true },
};

// allauth's headless API routes have no trailing slash (/api/auth/…/login).
// Under `trailingSlash: 'always'` the dev server 404s those paths before the
// Vite proxy can forward them, which breaks local sign-in. Production is a
// static build behind a reverse proxy that owns /api, so only relax the rule
// while the dev server is running.
const IS_DEV_SERVER = process.argv.includes('dev');

// https://astro.build/config
export default defineConfig({
  // Landing site is fully static — HTML + HTMX/Alpine only.
  // Switch to `output: 'server'` + @astrojs/node when porting
  // CMS-backed dynamic pages (see ASTRO_MIGRATION_PLAN §7).
  output: 'static',
  // The preview/audit scripts treat any failed request as a defect. The Astro
  // dev toolbar loads ~20 internal module chunks that abort on navigation, so
  // it must not be part of the local review surface.
  devToolbar: { enabled: false },
  // Emit directory-style routes so links such as /products/ resolve directly
  // through static hosts and Django's APPEND_SLASH contract.
  trailingSlash: IS_DEV_SERVER ? 'ignore' : 'always',
  site: siteUrl,
  integrations: [
    mdx(),
    // Alpine with the Intersect + Collapse plugins (see src/alpine.js) —
    // without them x-intersect reveals and x-collapse accordions no-op.
    alpinejs({ entrypoint: '@/alpine' }),
  ],
  vite: {
    server: {
      allowedHosts: true,
      proxy: apiProxy,
    },
    preview: {
      allowedHosts: true,
      proxy: apiProxy,
    },
    resolve: {
      alias: {
        // Project-level assets (fonts, icons, theme styles) — used by Layout
        // and Header components via `import … from '@assets/static/…'`.
        '@assets/styles': new URL('../assets/styles', import.meta.url).pathname,
        '@assets/static': new URL('../assets/static', import.meta.url).pathname,
        // Shared fusion-js modular TS bundles (htmx wrapper, SSE, fragments,
        // scroll reveal, theme) — consumed via src/fusion/* project bindings.
        '@fusion': fileURLToPath(
          new URL('../../../libs/django-fusion/js/fusion-js/src', import.meta.url),
        ),
      },
    },
    plugins: [
      // Tailwind 4 uses the Vite plugin (CSS-first config), not @astrojs/tailwind.
      tailwindcss(),
    ],
  },
  server: { port: PORT, host: true },
  preview: { port: PORT },
});