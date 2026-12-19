# apps.tasks

## Purpose
Task center / background job tracking UI and models.

## Owns
- `models.py`, `admin.py`, task views (mounted from root).

## URLs / namespace
- Mounted as `/tasks/` (`name="tasks"`).

## Installation
1. Add `"apps.tasks"` to `INSTALLED_APPS`.
2. Mount task center route.
3. Run migrations:
   ```bash
   python3 manage.py migrate tasks
   ```

## Separation notes
Task execution/broker config lives in settings/worker infra; this app is the tracking surface.
