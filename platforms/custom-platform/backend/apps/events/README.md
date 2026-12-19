# apps.events

## Purpose
Events/calendar/ticketing API and domain models.

## Owns
- `models.py`, `services.py`, `payments.py`, `api.py`, `admin.py`.
- `urls.py` for events API.

## URLs / namespace
- Mounted: `/apis/events/`
- Namespace: `events_api`

## Installation
1. Add `"apps.events"` to `INSTALLED_APPS`.
2. Include URLs:
   ```python
   path("apis/events/", include("apps.events.urls"))
   ```
3. Run migrations:
   ```bash
   python3 manage.py migrate events
   ```

## Separation notes
Event APIs are independent from learning/chat; keep cross-links via IDs/URLs, not model coupling where avoidable.
