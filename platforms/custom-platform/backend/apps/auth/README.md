# apps.auth

## Purpose
Authentication integration layer for django-allauth (headless API + server-rendered account pages) and local auth adapters.

## Owns
- `adapters.py` — allauth adapter customizations.
- `apps.py` — app config.

## Does not own
- User/person domain models (`apps.domain`).
- Login modal/frontend behavior (`frontend/` + templates).

## URLs / namespace
- Mounted by project `urls.py` via allauth:
  - `/api/auth/` (headless)
  - `/accounts/` (allauth pages)

## Installation
1. Ensure `"apps.auth"` and required allauth apps are in `INSTALLED_APPS`.
2. Configure allauth settings in `backend/settings.py`.
3. Run migrations:
   ```bash
   python3 manage.py migrate
   ```

## Separation notes
Keep auth-provider wiring here; do not couple learning/chat business logic to this app.
