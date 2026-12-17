# Vendored libraries — Kanakku clone

This directory is for any libraries that cannot or should not be imported
directly from npm through webpack.

For most dependencies, install them in
`POS/operit-dev/node_modules` and import them in the SCSS or JS
entry points. Use this `vendor/` folder only for:

- libraries with incompatible licenses for npm distribution,
- libraries that must be served as standalone assets for static preview pages,
- local in-repo copies of frontend components that have no npm package.

## Suggested layout when populated

```text
assets/vendor/
  bootstrap/
    css/
    js/
  chartjs/
  datatables/
  icon-fonts/
```

Do not commit large vendored libraries without a clear reason. Prefer npm +
webpack for anything that has a modern package.

## Related

- `assets/plugins/` — project-specific plugin entrypoints that import from
  vendored or npm libraries and wire them into the page.
- `assets/css/main.scss` — the SCSS entry point that should import Bootstrap
  and the fusion theme tokens when available.
