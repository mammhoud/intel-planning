# CSS assets — Kanakku clone

The CSS tree is layered:

- `main.scss` — entry point. Imports the fusion theme layer if available,
  Bootstrap, and project partials.
- `kanakku-admin.scss` — admin shell components: topbar, sidebar, widgets,
  tables, status badges, quick actions, activity feed.
- `bootstrap-overrides.scss` — Bootstrap variable tweaks and small component
  adjustments for the admin look.

Do not put page-specific styles in these globals. Page-specific styles should
stay close to the page template or in a per-page SCSS partial imported by the
page that needs it.
