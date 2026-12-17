const path = require('path');

/**
 * PostCSS configuration for the UBold (bol) theme.
 *
 * Applied when building via bol/webpack/bol.config.js.
 * Shares autoprefixer with the monorepo baseline; production builds
 * also run purgecss against the UBold source HTML.
 */

module.exports = (ctx) => ({
  plugins: {
    'postcss-import': {},
    'autoprefixer': {},
    'postcss-preset-env': {},
    ...(ctx.env === 'production' ? {
      '@fullhuman/postcss-purgecss': {
        content: [
          'assets/theme/bol/UBold/src/**/*.html',
          'assets/theme/bol/UBold/src/**/*.js',
          'assets/theme/bol/UBold/src/**/*.vue',
        ],
        defaultExtractor: (content) => {
          const broadMatches = content.match(/[^<>"'`\s]*[^<>"'`\s:]/g) || [];
          const innerMatches = content.match(/[^<>"'`\s.(){}[\]#=%]*[^<>"'`\s.(){}[\]#=%:]/g) || [];
          return broadMatches.concat(innerMatches);
        },
        safelist: {
          standard: [
            /^btn-/,
            /^card-/,
            /^sidenav-/,
            /^topbar-/,
            /^app-/,
            /^menu-/,
            /^data-/,
          ],
          deep: [/^ti-/, /^side-nav/, /^content-page/],
        },
        variables: true,
        fontFace: true,
        keyframes: true,
      }
    } : {})
  }
});
