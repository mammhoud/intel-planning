# core (shared platform infrastructure)

## Purpose
Shared, cross-cutting infrastructure for the custom-platform backend: plugin catalogue, permissions, theme, shared admin controls, and utilities.

## Owns
- `catalogue.py` — plugin declaration/order/mounting (`PLUGINS`, `ROOT_MOUNTED`, enable/disable).
- `models.py` — `PluginState`.
- `admin.py` — Unfold admin for plugin state and role groups.
- `theme.py` — Operit palette/tokens/logo/Unfold color mapping.
- `permissions.py` — role/action permission checks.
- `wagtail_hooks.py` — core Wagtail admin hooks/snippets.
- `management/commands/` — `plugins_list`, `plugins_enable`, etc.

## Installation
1. Add `"core"` to `INSTALLED_APPS`.
2. Run migrations:
   ```bash
   python3 manage.py migrate core
   ```
3. Configure Unfold/theme via `core.theme` in `settings.py`.

## Separation notes
`core` must not import plugin internals eagerly except through catalogue declarations; plugins/apps may depend on `core`.
