# apps.pages

## Purpose
Public page APIs, fragments, page models, redirects, and seed/render support for the Astro + Django dual-road site.

## Owns
- `api.py` — JSON/fragment endpoints (auth status, pages, shop, courses, etc.).
- `models.py`, `wagtail_hooks.py`, templates.
- `management/commands/` seeds/render helpers.
- `redirects.py`, `brand_spec.py`.

## URLs / namespace
Mounted in root `urls.py` as API/fragment routes (no single app namespace). Landing page handlers use `pages` namespace.

## Installation
1. Add `"apps.pages"` to `INSTALLED_APPS`.
2. Ensure root API/fragment routes are present.
3. Run migrations and seeds as needed:
   ```bash
   python3 manage.py migrate pages
   python3 manage.py seed_pages
   ```

## Separation notes
`pages` is the web delivery layer; do not move plugin-owned domain rules into it.
