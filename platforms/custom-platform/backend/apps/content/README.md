# apps.content

## Purpose
Wagtail content/domain content models and editorial support (navigation, site settings, content blocks/services).

## Owns
- `models/` — content/navigation/settings models.
- `blocks.py` — StreamField blocks.
- `context_processors.py` — nav/footer/settings context.
- `wagtail_hooks.py` / admin integrations as applicable.
- `management/commands/` content utilities.

## URLs / namespace
No public URL namespace; exposed through Wagtail admin and template context.

## Installation
1. Add `"apps.content"` to `INSTALLED_APPS`.
2. Run migrations:
   ```bash
   python3 manage.py migrate content
   ```
3. Seed/navigation commands as needed (project commands).

## Separation notes
Content models stay here; page rendering handlers belong in `apps.handlers`/`apps.pages`.
