# plugins.blog

## Purpose
Blog/article plugin with editorial/moderation flows.

## Owns
- `models.py`, `services.py`, `views.py`, `permissions.py`.
- `site.py`, migrations, templates.

## URLs / namespace
- Mounted through plugin catalogue/components module (see `core/catalogue.py`).

## Installation
1. Keep `blog` enabled in `core.catalogue` / plugin state.
2. Run migrations:
   ```bash
   python3 manage.py migrate blog
   ```

## Separation notes
Article submission/moderation rules belong here; Wagtail page rendering stays in pages/content layers.
