# apps.handlers

## Purpose
Fusion landing page handlers and page-level view composition (Django-rendered road).

## Owns
- `fusion.py` — landing pages application registration.
- `views.py`, `urls.py`, `fragments.py`, middleware.

## URLs / namespace
- Mounted at root via `landing_pages_application` as namespace `pages`.

## Installation
1. Add `"apps.handlers"` to `INSTALLED_APPS`.
2. Mount landing application in root `urls.py` before Wagtail catch-all.

## Separation notes
Handlers compose pages; keep business logic in plugins/apps services.
