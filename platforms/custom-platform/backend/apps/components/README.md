# apps.components

## Purpose
Shared Django template components/tags used by server-rendered pages and fragments.

## Owns
- Component templates under `blocks/`, `common/`, `content/`, `listing/`, `search/`, `contact/`.
- `templatetags/` helpers for component rendering.

## Does not own
- Product business logic (lives in domain/plugins/apps).
- Wagtail page models (lives in `apps.content`/`apps.pages`).

## Installation
1. Ensure `"apps.components"` is in `INSTALLED_APPS`.
2. Ensure template dirs/static assets are configured (default project settings).

## Separation notes
Keep components presentation-focused; avoid importing plugin view internals here.
