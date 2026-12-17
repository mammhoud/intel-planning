/**
 * Kanakku admin shell — app.js
 *
 * Webpack entry point for the cloned Kanakku admin theme.
 *
 * This is deliberately a thin shell: it initializes dashboard widgets,
 * the notification bell, the language switcher, and any page-level
 * plugins that should run after DOM ready. Page-specific logic should
 * live in separate modules imported here, not inline in HTML.
 */

import './admin-shell';
import './dashboard-widgets';
import './notifications';

// If Bootstrap JS is bundled through webpack, import it once here so the
// bundle picks up Popper and component initializers in the right order.
//
// import 'bootstrap/js/dist/dropdown';
// import 'bootstrap/js/dist/modal';
// import 'bootstrap/js/dist/collapse';
// import 'bootstrap/js/dist/tooltip';
// import 'bootstrap/js/dist/popover';

// Chart plugin startup if the page uses charts
//
// import './plugins/charts';

// Print / receipt plugin startup if thermal printer preview is needed
//
// import './plugins/print';

// Datatable plugin startup for list pages
//
// import './plugins/datatable';
