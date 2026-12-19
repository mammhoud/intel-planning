# plugins.portfolio

## Purpose
Portfolio plugin for project/work showcase items.

## Owns
- `models.py`, `views.py`, `site.py`, migrations, templates.

## URLs / namespace
- Mounted through plugin catalogue/components module (see `core/catalogue.py`).

## Installation
1. Keep `portfolio` enabled in `core.catalogue` / plugin state.
2. Run migrations:
   ```bash
   python3 manage.py migrate portfolio
   ```

## Separation notes
Portfolio content models belong here; shared theme/admin styling comes from `core`.
