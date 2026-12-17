/**
 * Operit Custom Platform Research Webpack Configuration
 *
 * Extends the shared @webpack/base.config.js factory.
 * Bundles project-specific SCSS/JS assets into versioned bundles consumed
 * by django-webpack-loader via {% render_bundle %} template tags.
 *
 * Build commands:
 *   # Development (watch mode)
 *   npx webpack --config webpack/operit-custom-platform.config.js --mode=development --watch
 *
 *   # Production
 *   npx webpack --config webpack/operit-custom-platform.config.js --mode=production
 *
 *   # Via the Makefile
 *   cd Clients/operit-custom-platform && make build
 *
 * Output (site-local assets tree, mounted at /app/assets in the container):
 *   Clients/operit-custom-platform/assets/bundles/operit-custom-platform/
 *   ├── app.[contenthash].js
 *   ├── main.[contenthash].css
 *   ├── vendor.[contenthash].js
 *   ├── bundles.json          ← consumed by django-webpack-loader
 *   └── libs/                 ← copied static libs
 *
 * The backend registers this dir in STATICFILES_DIRS under the
 * bundles/operit-custom-platform/ namespace, so collectstatic copies it into STATIC_ROOT
 * and the shared Nginx proxy serves it at /static/bundles/operit-custom-platform/.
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
  name: 'operit-custom-platform',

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
  // Bundles land in the shared monorepo tree (assets/bundles/operit-custom-platform/,
  // beside assets/media/operit-custom-platform-research/) using the site's public identity
  // 'operit-custom-platform-research' so the shared Nginx proxy can map them at
  // /static/bundles/operit-custom-platform/ without renaming. The backend registers this
  // dir in STATICFILES_DIRS (see backend/settings.py) so collectstatic serves
  // them from STATIC_ROOT and WEBPACK_LOADER/FUSION_ASSET_PIPELINE find the
  // stats file at assets/bundles/operit-custom-platform/bundles.json.
  outputPath: 'assets/bundles/operit-custom-platform',
  outputPublic: '/static/bundles/operit-custom-platform/',

  // ── Resolve aliases ──────────────────────────────────────────────────
  aliases: {
    '@operit-custom-platform': 'assets/static',
    '@operit-custom-platform-styles': 'assets/static/styles',
    '@operit-custom-platform-js': 'assets/static/js',
    '@operit-custom-platform-images': 'assets/static/images',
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
║  🏥 Operit Custom Platform Research Webpack                                    ║
║  Output: assets/bundles/operit-custom-platform/                       ║
║  Public: /static/bundles/operit-custom-platform/                      ║
║  django-webpack-loader → {% render_bundle 'main' %}         ║
╚══════════════════════════════════════════════════════════════╝
`);
