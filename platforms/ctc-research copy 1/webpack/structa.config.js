/**
 * Structa CTC Research Webpack Configuration
 *
 * Extends the shared @webpack/base.config.js factory.
 * Bundles project-specific SCSS/JS assets into versioned bundles consumed
 * by django-webpack-loader via {% render_bundle %} template tags.
 *
 * Build commands:
 *   # Development (watch mode)
 *   npx webpack --config webpack/structa.config.js --mode=development --watch
 *
 *   # Production
 *   npx webpack --config webpack/structa.config.js --mode=production
 *
 *   # Via the Makefile
 *   cd Clients/ctc-research && make build
 *
 * Output (site-local assets tree, mounted at /app/assets in the container):
 *   Clients/ctc-research/assets/bundles/ctc-research/
 *   ├── app.[contenthash].js
 *   ├── main.[contenthash].css
 *   ├── vendor.[contenthash].js
 *   ├── bundles.json          ← consumed by django-webpack-loader
 *   └── libs/                 ← copied static libs
 *
 * The backend registers this dir in STATICFILES_DIRS under the
 * bundles/ctc-research/ namespace, so collectstatic copies it into STATIC_ROOT
 * and the shared Nginx proxy serves it at /static/bundles/ctc-research/.
 *
 * Template usage:
 *   {% load render_bundle from webpack_loader %}
 *   {% render_bundle 'main' 'css' %}
 *   {% render_bundle 'app' 'js' %}
 */

const path = require('path');
const createConfig = require('../../../webpack/base.config');

const PROJECT_ROOT = path.resolve(__dirname, '..');

module.exports = createConfig({
  name: 'structa',

  projectRoot: PROJECT_ROOT,

  // ── Entry points ─────────────────────────────────────────────────────
  // Replaces the CSS-only 'main' auto-entry from base.config.js with a
  // combined SCSS + JS bundle.  Templates reference this as:
  //   {% render_bundle 'main' 'css' %}   (SCSS → CSS output)
  //   {% render_bundle 'main' 'js' %}    (JS output)
  // The 'app' auto-entry (app.js only) is also available for JS-only pages.
  entries: {
    main: [
      'assets/static/styles/main.scss',
      'assets/static/js/app.js',
    ],
  },

  // ── Output ───────────────────────────────────────────────────────────
  // Bundles land in the project tree (Clients/ctc-research/assets/bundles/ctc-research/,
  // beside Clients/ctc-research/assets/media/) using the site's public identity
  // 'ctc-research' so the shared Nginx proxy can map them at
  // /static/bundles/ctc-research/ without renaming. The backend registers this
  // dir in STATICFILES_DIRS (see backend/settings.py) so collectstatic serves
  // them from STATIC_ROOT and WEBPACK_LOADER/FUSION_ASSET_PIPELINE find the
  // stats file at Clients/ctc-research/assets/bundles/ctc-research/bundles.json.
  outputPath: 'assets/bundles/ctc-research',
  outputPublic: '/static/bundles/ctc-research/',

  // ── Resolve aliases ──────────────────────────────────────────────────
  aliases: {
    '@structa': 'assets/static',
    '@structa-styles': 'assets/static/styles',
    '@structa-js': 'assets/static/js',
    '@structa-images': 'assets/static/images',
    '@lms': 'assets/static',         // legacy alias for backward compat
    // django-fusion integration
    '@fusion': path.resolve(PROJECT_ROOT, '../../libs/django-fusion/src/django_fusion/assets'),
  },

  // ── Additional SCSS include paths ────────────────────────────────────
  scssIncludes: [
    'assets/static/styles',
    '../../libs/django-fusion/src/django_fusion/assets',
  ],
});

// ── Console summary ────────────────────────────────────────────────────────
console.log(`
╔══════════════════════════════════════════════════════════════╗
║  🏥 CTC Research Webpack                                    ║
║  Output: assets/bundles/ctc-research/                       ║
║  Public: /static/bundles/ctc-research/                      ║
║  django-webpack-loader → {% render_bundle 'main' %}         ║
╚══════════════════════════════════════════════════════════════╝
`);
