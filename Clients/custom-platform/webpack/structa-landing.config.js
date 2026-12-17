/**
 * Custom Platforms Webpack Configuration
 *
 * Builds the Django-road bundles (SCSS + JS) consumed by
 * django-webpack-loader via `{% render_bundle 'landing' %}`.
 *
 * Self-contained: extends the VENDORED `webpack/base.config.js` factory
 * (copied from the legacy shared `webpack/` so this project has no
 * build-time imports outside its own directory; `webpack/` stays for
 * the other sites). Peer dependencies resolve from this project's own
 * node_modules.
 *
 * Build commands (see Makefile: `make install-assets build-assets`):
 *   # Development (watch mode)
 *   npx webpack --config webpack/structa-landing.config.js --mode=development --watch
 *
 *   # Production
 *   npx webpack --config webpack/structa-landing.config.js --mode=production
 *
 *   # Via the Makefile
 *   make build-assets
 *
 * Output:
 *   backend/assets/static/bundles/
 *   ├── landing.[contenthash].js
 *   ├── landing.[contenthash].css
 *   ├── app.[contenthash].js
 *   ├── vendor.[contenthash].js
 *   ├── bundles.json          ← consumed by django-webpack-loader
 *   └── libs/                 ← copied static libs
 */

const path = require('path');
const createConfig = require('./base.config');

const PROJECT_ROOT = path.resolve(__dirname, '..');

module.exports = createConfig({
  name: 'structa-landing',

  projectRoot: PROJECT_ROOT,

  // ── Entry points ─────────────────────────────────────────────────────
  entries: {
    landing: [
      'assets/styles/_index.scss',
      'assets/static/js/app.js',
    ],
  },

  // ── Output ───────────────────────────────────────────────────────────
  outputPath: 'backend/assets/static/bundles',
  outputPublic: '/static/bundles/',

  // ── Resolve aliases ──────────────────────────────────────────────────
  aliases: {
    '@landing': 'assets/static',
    '@landing-styles': 'assets/static/styles',
    '@landing-js': 'assets/static/js',
    '@landing-images': 'assets/static/images',
    // NOTE: the old `@fusion` alias into libs/django-fusion/src/… was removed
    // for project self-containment — no asset in this tree imports it (the
    // `@fusion:` strings in templates are Alpine event prefixes, not imports).
  },

  // Project-local SCSS include paths only (no outside directories).
  scssIncludes: [
    'assets/styles',
    'assets/static/styles',
  ],
});

// ── Console summary ─────────────────────────────────────────────────────────
console.log(`
╔══════════════════════════════════════════════════════════════╗
║  🌐 Custom Platforms Webpack                                   ║
║  Output: backend/assets/static/bundles/                      ║
║  Public: /static/bundles/                                    ║
║  django-webpack-loader → {% render_bundle 'landing' %}       ║
╚══════════════════════════════════════════════════════════════╝
`);
