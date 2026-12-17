# Plugin entrypoints — Kanakku clone

Page-specific JS modules that wire external libraries into the admin shell
should live here. The `app.js` entry point imports the modules it needs, so
plugins are loaded only on pages that use them.

Current suggested modules:

- `plugins/datatable.js` — table enhancement layer for list pages.
- `plugins/charts.js` — chart initialization wrapper.
- `plugins/print.js` — print/receipt preview helper.
- `plugins/editor.js` — inline editor helpers for detail pages.

Keep each plugin focused on one responsibility. If a plugin is only useful on
one page, scope it to that page's markup and do not make it global.

## Example pattern

```js
// plugins/datatable.js
const DataTablePlugin = (() => {
  function init(table) {
    // enhance the table
  }

  function initAll() {
    document.querySelectorAll('[data-kk-datatable]').forEach(init);
  }

  return { init, initAll };
})();

document.addEventListener('DOMContentLoaded', () => {
  DataTablePlugin.initAll();
});

export {};
```
