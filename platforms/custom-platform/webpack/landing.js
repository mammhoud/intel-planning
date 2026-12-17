/**
 * Custom Platforms — django-fusion webpack WORKSPACE config
 *
 * ⚠️  This is a WORKSPACE CONFIG consumed by libs/django-fusion/webpack.config.js
 *     via FUSION_WEBPACK_WORKSPACE_PATH. It only defines django-fusion component
 *     asset overrides. It is an alternative to the project-local build below.
 *
 * For the canonical full project webpack build (SCSS, JS, images, vendor
 * splitting), use structa-landing.config.js with the vendored base.config.js:
 *
 *   make install-assets build-assets          # canonical (Makefile)
 *
 * django-fusion-driven workflow (equivalent output):
 *   FUSION_WEBPACK_WORKSPACE=landing \
 *     FUSION_WEBPACK_WORKSPACE_PATH=<this file> \
 *     FUSION_PROJECT_ROOT=<custom-platform dir> \
 *     npx webpack --config webpack.config.js     # run in libs/django-fusion
 *
 * Entry points:
 *   - fusion:   django-fusion base SCSS/JS (inherited from default)
 *   - landing:  structa-specific SCSS/JS entries
 */

const path = require("path");

// Resolve paths relative to this file's location
const LANDING_ROOT = process.env.FUSION_PROJECT_ROOT
  ? path.resolve(process.env.FUSION_PROJECT_ROOT)
  : path.resolve(__dirname, "..");

module.exports = {
  /** Additional entry points beyond the base "fusion" entry */
  entries: {
    landing: [
      path.join(LANDING_ROOT, "assets", "static", "styles", "main.scss"),
      path.join(LANDING_ROOT, "assets", "static", "js", "app.js"),
    ],
  },

  /** Output overrides */
  output: {
    path: path.join(LANDING_ROOT, "backend", "assets", "static", "bundles"),
    publicPath: "/static/bundles/",
  },

  /** Landing-specific resolve aliases */
  aliases: {
    "@landing-styles": path.join(LANDING_ROOT, "assets", "static", "styles"),
    "@landing-js": path.join(LANDING_ROOT, "assets", "static", "js"),
    "@landing-images": path.join(LANDING_ROOT, "assets", "static", "images"),
  },

  /** Additional plugins */
  plugins: [],

  /** Workspace metadata */
  metadata: {
    name: "landing",
    label: "Custom Platforms Landing Workspace",
    description: "Asset bundle for the structa-landing Astro + Django/Wagtail site.",
    version: "1.0.0",
    project: "Clients/custom-platform/",
  },
};
