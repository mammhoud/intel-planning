# JavaScript assets — Kanakku clone

The JS tree is split by responsibility so webpack can split chunks cleanly.

Current modules:

- `app.js` — entry point. Imports the shell and feature modules.
- `admin-shell.js` — topbar, language switcher, notifications bell,
  sidebar active-state syncing.
- `dashboard-widgets.js` — revenue, invoice overview, weekly sales,
  payment distribution, activity feed, top customers.
- `notifications.js` — notification panel behavior, reusable outside the
  shell when needed.

Principles:

- Avoid inline script blocks in HTML where possible.
- Keep page-specific logic in plugins or per-page modules.
- If a library is heavy (charts, datatables, editor), import it only on
  pages that need it so the common shell stays lean.
