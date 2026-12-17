/**
 * Evidara Webpack Workspace (for django-fusion webpack)
 *
 * ⚠️  This is a WORKSPACE CONFIG consumed by libs/django-fusion/webpack.config.js
 *     via FUSION_WEBPACK_WORKSPACE_PATH. It only defines django-fusion component
 *     asset overrides.
 *
 * For full project webpack builds (SCSS, JS, images, vendor splitting),
 * use structa.config.js which extends webpack/base.config.js.
 *
 * Loaded when FUSION_WEBPACK_WORKSPACE=structa or
 * FUSION_WEBPACK_WORKSPACE_PATH points here.
 *
 * Entry points:
 *   - fusion:  django-fusion base SCSS/JS (inherited from default)
 *   - structa:  Evidara-specific SCSS/JS entries
 *
 * Usage:
 *   cd libs/django-fusion
 *   FUSION_WEBPACK_WORKSPACE=structa \
 *     FUSION_WEBPACK_WORKSPACE_PATH=../../Clients/operit-custom-platform/webpack/structa.js \
 *     FUSION_PROJECT_ROOT=../../Clients/operit-custom-platform \
 *     npx webpack --config webpack.config.js
 */

const path = require("path");

// Resolve paths relative to this file's location
const STRUCTA_ROOT = process.env.FUSION_PROJECT_ROOT
  ? path.resolve(process.env.FUSION_PROJECT_ROOT)
  : path.resolve(__dirname, "..");

module.exports = {
  /** Additional entry points beyond the base "fusion" entry */
  entries: {
    main: [
      path.join(STRUCTA_ROOT, "assets", "static", "styles", "main.scss"),
      path.join(STRUCTA_ROOT, "assets", "static", "js", "app.js"),
    ],
  },

  /** Output overrides */
  output: {
    path: path.join(STRUCTA_ROOT, "assets", "static", "bundles"),
    publicPath: "/static/bundles/",
  },

  /** Structa-specific resolve aliases */
  aliases: {
    "@structa-styles": path.join(STRUCTA_ROOT, "assets", "static", "styles"),
    "@structa-js": path.join(STRUCTA_ROOT, "assets", "static", "js"),
    "@structa-images": path.join(STRUCTA_ROOT, "assets", "static", "images"),
  },

  /** Additional plugins */
  plugins: [],

  /** Workspace metadata */
  metadata: {
    name: "structa",
    label: "Evidara Workspace",
    description: "Asset bundle for the Evidara Django/Wagtail site.",
    version: "1.0.0",
    project: "Clients/operit-custom-platform/",
  },
};
