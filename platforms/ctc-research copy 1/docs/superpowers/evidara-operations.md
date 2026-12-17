# Operit Custom Platform Research — Operations Guide

Commands, environment variables, users, and preview steps for the local Django + Wagtail + Astro stack.

## 1. Users and Superusers

The local SQLite database (`backend/dev_db.sqlite3`) already contains these accounts:

| Username | Email | Staff | Superuser | Active | Notes |
|---|---|---|---|---|---|
| `admin` | `admin@operit-custom-platform.local` | yes | yes | yes | Primary administrative account |
| `e2e-admin` | `e2e-admin@operit-custom-platform.local` | yes | yes | yes | E2E test administrative account |
| `e2e-probe-1793121774` | `e2e-probe-1793121774@example.com` | no | no | yes | E2E test participant probe |

No new users were created during the courses-removal / event-controls work. To create an additional superuser:

```bash
cd /Users/mammhoud/Workspace/projects/Clients/ctc-research/backend
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py createsuperuser
```

To list all users:

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
for u in User.objects.all():
    print(u.username, u.email, 'staff=', u.is_staff, 'super=', u.is_superuser)
"
```

## 2. Environment Variables

Set these before running backend commands:

| Variable | Example | Purpose |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | `settings` | Django settings package (backend package form) |
| `DJANGO_SITE` | `operit-custom-platform` | Site identity used by `configure_site_environment` |
| `DJANGO_WEBSITE` | `operit-custom-platform` | Alias for `DJANGO_SITE` |
| `WEBSITE` | `operit-custom-platform` | Dispatcher alias used by `Makefile` |
| `WEBSITE_NAME` | `operit-custom-platform` | Rendered site name |
| `PROJECT_PATH` | `operit-custom-platform` | Project path for settings bootstrap |
| `MODULE` | `FUSION` | Fusion module name |
| `DEBUG` | `true` | Enable Django debug mode |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,0.0.0.0` | Comma-separated allowed hosts |
| `SERVER_ENV` | `development` | Controls email strategy (console vs mailpit/smtp) |
| `EMAIL_STRATEGY` | `console` | `console` (prints mail), `mailpit`, or `smtp` |
| `EMAIL_HOST` | `localhost` | SMTP host |
| `EMAIL_PORT` | `1025` | SMTP port |
| `MAILPIT_HOST` | `localhost` | Mailpit host |
| `MAILPIT_PORT` | `1025` | Mailpit port |
| `MEDIA_ROOT` | `/app/media` | Override media root in containers |
| `STATIC_ROOT` | `/app/static` | Override static root in containers |
| `CTC_DB_PATH` | custom path | Override SQLite database location |
| `PAYMENTS_DEFAULT_PROVIDER` | `stripe` | Default payment provider |
| `PAYMENTS_MOCK_MODE` | `false` | Enable mock payment completion in dev |
| `STRIPE_PUBLISHABLE_KEY` | `pk_test_...` | Stripe publishable key |
| `WORKSPACE_DIR` | `/Users/mammhoud/Workspace` | Workspace root (configs resolution) |
| `DJANGO_SUPERUSER_USERNAME` | `admin` | Non-interactive createsuperuser username |
| `DJANGO_SUPERUSER_EMAIL` | `admin@operit-custom-platform.local` | Non-interactive createsuperuser email |
| `DJANGO_SUPERUSER_PASSWORD` | `changeme` | Non-interactive createsuperuser password |
| `DJANGO_ADMIN_PASSWORD` | `changeme` | Password used to reset/change the `admin` account |

Typical local dev invocation:

```bash
cd /Users/mammhoud/Workspace/projects/Clients/ctc-research/backend
export DJANGO_SETTINGS_MODULE=settings
export DJANGO_SITE=operit-custom-platform
export WEBSITE=operit-custom-platform
export DEBUG=true
export SERVER_ENV=development
```

## 3. Backend Commands

All backend commands run from `Clients/ctc-research/backend/`.

### 3.1 System check

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py check
```

Expected: only the pre-existing `templates.W003` warning (duplicate `components` template tag module). Zero errors.

### 3.2 Run development server

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py runserver 127.0.0.1:5071
```

Server binds to `http://127.0.0.1:5071`.

### 3.3 Migrations

```bash
# Show migration state
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py showmigrations

# Check for unapplied model changes
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py makemigrations --check --dry-run

# Apply migrations
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py migrate
```

### 3.4 Shell

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py shell
```

### 3.5 Create superuser

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py createsuperuser
```

### 3.5 Create superuser

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py createsuperuser
```

Non-interactive (via env vars):

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform \
  DJANGO_SUPERUSER_USERNAME=admin \
  DJANGO_SUPERUSER_EMAIL=admin@operit-custom-platform.local \
  DJANGO_SUPERUSER_PASSWORD=changeme \
  .venv/bin/python manage.py createsuperuser --noinput
```

### 3.6 Change / reset a user password

Change the `admin` password (interactive):

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py changepassword admin
```

Change the `admin` password non-interactively via shell:

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
u = User.objects.get(username='admin')
u.set_password('changeme')
u.save()
print('Password changed for', u.username)
"
```

Reset any user's password (staff can reset others):

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
for username in ('admin', 'e2e-admin'):
    u = User.objects.get(username=username)
    u.set_password('changeme')
    u.save()
    print('Reset password for', u.username)
"
```

### 3.7 Collect static

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py collectstatic --noinput
```

### 3.8 Production server (WSGI/ASGI auto-select)

```bash
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py server
```

## 4. Frontend Commands

All frontend commands run from `Clients/ctc-research/frontend/`.

### 4.1 Type/build check

```bash
npm run check
```

### 4.2 Dev server (proxied to local backend)

```bash
PUBLIC_BUILD_API_URL=http://127.0.0.1:5071 npm run dev -- --port 3003 --host 127.0.0.1
```

Frontend binds to `http://127.0.0.1:3003`.

### 4.3 Production build

```bash
npm run build
```

### 4.4 Unit tests

```bash
npm run test
```

### 4.5 E2E (Playwright)

```bash
npx playwright test
```

## 5. Project Dispatcher (from `projects/`)

```bash
cd /Users/mammhoud/Workspace/projects

# Show resolved config for Evidara
make show-config WEBSITE=operit-custom-platform

# Backend check
make check WEBSITE=operit-custom-platform

# Backend test
make test WEBSITE=operit-custom-platform

# Run dev stack
make run-dev WEBSITE=operit-custom-platform
```

## 6. Preview URLs

| Service | URL | Purpose |
|---|---|---|
| Backend API | `http://127.0.0.1:5071/` | Django + Wagtail backend |
| Frontend | `http://127.0.0.1:3003/` | Astro frontend shell |
| Admin (Wagtail) | `http://127.0.0.1:5071/admin/` | Wagtail admin (login as `admin` / `e2e-admin`) |
| Auth status API | `http://127.0.0.1:5071/apis/auth/status/` | Auth + event summary JSON |
| Events list API | `http://127.0.0.1:5071/apis/events/` | Published events JSON |
| Courses (removed) | `http://127.0.0.1:5071/courses/` | Should return 404 |

## 7. Quick Sanity Checks

```bash
# Backend health
curl -s http://127.0.0.1:5071/apis/auth/status/ | head -c 300

# Published events (should return results)
curl -s "http://127.0.0.1:5071/apis/events/?status=published" | head -c 300

# Courses removed (expect 404)
curl -s -o /dev/null -w "courses: %{http_code}\n" http://127.0.0.1:5071/courses/

# Learning removed (expect 404)
curl -s -o /dev/null -w "learning: %{http_code}\n" http://127.0.0.1:5071/learning/

# Frontend home
curl -s -o /dev/null -w "frontend: %{http_code}\n" http://127.0.0.1:3003/
```

Expected results:
- `/apis/auth/status/` → `200`, contains `"events"` (not `"learning"`), with `"authenticated": false`
- `/apis/events/?status=published` → `200`, returns `{"results": [...], "count": N}` with event rows
- `/courses/` → `404` (LMS removed)
- `/learning/` → `404` (LMS removed)
- Frontend home → `200`
- `/admin/login/` → `200` (Wagtail admin login page)

## 7.1 Full Endpoint Result Table

Run these against a running backend (`127.0.0.1:5071`):

| Endpoint | Method | Expected Status | Expected Body |
|---|---|---|---|
| `/apis/auth/status/` | GET | 200 | `{"authenticated": false, "events": {...}, ...}` |
| `/apis/events/` | GET | 200 | `{"results": [...], "count": N, ...}` |
| `/apis/events/?status=published` | GET | 200 | Only `status: "published"` events |
| `/apis/events/organizer/` | GET (anon) | 401 | `{"status": "error", "code": "auth_required", ...}` |
| `/courses/` | GET | 404 | HTML/JSON 404 |
| `/learning/` | GET | 404 | HTML/JSON 404 |
| `/api/courses/` | GET | 404 | JSON 404 |
| `/admin/login/` | GET | 200 | Wagtail admin login form |
| `/admin/` | GET (anon) | 302 | Redirect to `/admin/login/` |

Run these against a running frontend (`127.0.0.1:3003`):

| Endpoint | Method | Expected Status | Notes |
|---|---|---|---|
| `/` | GET | 200 | Home page, events teaser (no course carousel) |
| `/events/` | GET | 200 | Public event list |
| `/about/education/` | GET | 200 | Repurposed "Events and workshops" |
| `/profile/` | GET (anon) | 200 | Profile shell, sign-in prompt (no courses panel) |

## 7.2 Command Result Summary

| Command | Expected Exit Code | Expected Output Signal |
|---|---|---|
| `manage.py check` | 0 | Only `templates.W003` warning, no errors |
| `manage.py migrate` | 0 | `OK` / no unapplied migrations |
| `manage.py makemigrations --check --dry-run` | 0 | `No changes detected` |
| `npm run check` | 0 | `0 errors` |
| `npm run build` | 0 | Build completes, 32+ pages, no course routes |
| `npm run test` | 0 | All unit tests pass |
| `npx playwright test` | 0 | E2E specs pass (credential-gated specs reported as skips) |


## 8. Run Both Servers (Convenience)

Open two terminals:

**Terminal A — Backend:**
```bash
cd /Users/mammhoud/Workspace/projects/Clients/ctc-research/backend
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py runserver 127.0.0.1:5071
```

**Terminal B — Frontend:**
```bash
cd /Users/mammhoud/Workspace/projects/Clients/ctc-research/frontend
PUBLIC_BUILD_API_URL=http://127.0.0.1:5071 npm run dev -- --port 3003 --host 127.0.0.1
```

Then open `http://127.0.0.1:3003/` in the browser.

## 9. Logs

Running servers write to:
- `/tmp/operit-custom-platform-backend.log`
- `/tmp/operit-custom-platform-frontend.log`

Preview artifacts (if generated):
- `/tmp/operit-custom-platform-pages/report.json`
- `/tmp/operit-custom-platform-pages/shots/*.png`

## 10. Database

Local SQLite file:
```
Clients/ctc-research/backend/dev_db.sqlite3
```

Pre-removal backup:
```
/tmp/operit-custom-platform-dev_db.sqlite3.pre-removal
```

LMS fixture backup:
```
/tmp/operit-custom-platform-lms-backup.json
```

Never run destructive DB operations (`migrate learning zero`, `drop tables`, `flush`) against a shared/production database without explicit confirmation. Local SQLite drops are safe; production requires the table-drop runbook.

## 11. Event Operations Added 2026-11-06

### 11.1 Waitlist hold expiry

A promoted paid waitlist seat is reserved for **24 hours**
(`WAITLIST_HOLD_MINUTES` in `apps/pages/events/services/lifecycle.py`).
Promotion sets `EventRegistration.hold_expires_at` and sends
`emails/event_waitlist_promotion.html`; confirmation clears the hold.

```bash
cd backend

# Preview due releases (changes nothing)
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py expire_event_holds --dry-run

# Release due holds and promote the next waitlisted person
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py expire_event_holds

# Scope to one event
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py expire_event_holds --event <slug>
```

Schedule the non-dry-run command (cron/systemd timer/APScheduler) at least hourly.
The same expiry also runs inline whenever a seat is released.

### 11.2 Organizer ticket and registration API

All routes are owner-scoped (staff may manage any event):

| Endpoint | Method | Purpose |
|---|---|---|
| `/apis/events/organizer/<slug>/tickets/` | GET, POST | List/create ticket tiers |
| `/apis/events/organizer/<slug>/tickets/<pk>/` | PATCH, DELETE | Edit/remove a tier |
| `/apis/events/organizer/<slug>/registrations/` | GET | Registrations with attendees |
| `/apis/events/organizer/<slug>/registrations/export/` | GET | CSV attendee sheet (door list) |

Ticket edits by an organizer are limited to `draft` and `pending_review`
events; staff can edit published events (`403 ticket_locked` otherwise).

### 11.3 Dropping the legacy LMS tables

The `lms_*` tables are already absent locally. On a database that predates
the LMS removal:

```bash
cd backend

# 1. Back up first
cp dev_db.sqlite3 "/tmp/operit-custom-platform-pre-lms-drop-$(date +%Y%m%d%H%M).sqlite3"

# 2. Preview the exact table list (also the default with no flags)
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py drop_lms_tables --dry-run

# 3. Apply
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py drop_lms_tables --confirm
```

The command refuses to run while `apps.learning` is installed, only drops
identifiers matching `lms_*`, and clears the `learning` rows from
`django_migrations` unless `--keep-migration-records` is passed.

> **Merged product:** the Evidara/ctc-research union keeps the course app, so
> `apps.learning` is installed and this command now refuses deliberately. It
> remains only as a guard/runbook for a database that still carries legacy
> `lms_*` tables; `backend/tests/test_drop_lms_tables.py` pins the refusal.

### 11.4 Schema state

Applied in this session: `events/0004_eventregistration_hold_expires_at` and
`shared/0009_remove_person_course_updates_notifications_and_more`. The latter
was missing entirely, so reading a `Person` raised
`no such column: profiles.event_updates_notifications`.

`makemigrations --check` still reports pre-existing `accounts`, `blog` and
`products` drift; it is unrelated to events and needs its own review before
generating migrations.

## 12. Local Preview and Browser E2E

### 12.1 Preview URLs

| Surface | URL |
|---|---|
| Site preview | `http://127.0.0.1:3003/` |
| Events | `http://127.0.0.1:3003/events/` |
| Profile (signed out/in) | `http://127.0.0.1:3003/profile/` |
| Wagtail admin | `http://127.0.0.1:5071/admin/` |
| Page preview | Admin → Pages → edit a page → **Preview** |

Dev sign-in needs a local account; set one with the reset snippet in §3.6, then
use the header **Log In** modal.

> Astro's dev server runs with `trailingSlash: 'ignore'` so allauth's no-slash
> headless routes (`/api/auth/browser/v1/auth/login`) reach the backend proxy.
> Production builds keep `trailingSlash: 'always'` and emit `<route>/index.html`.

### 12.2 Seed the events fixture

The checkout specs need at least one upcoming event:

```bash
cd backend
DEBUG=true DJANGO_SITE=operit-custom-platform .venv/bin/python manage.py loaddata \
  "$(pwd)/assets/fixtures/events.json"
```

The checked-in fixture dates run through 2027. If they fall into the past, the
event page still renders but deliberately omits the checkout block.

### 12.3 Run Playwright against the local stack

```bash
cd frontend
E2E_FRONTEND_URL=http://127.0.0.1:3003 \
E2E_BACKEND_URL=http://127.0.0.1:5071 \
E2E_ADMIN_EMAIL=<admin email> \
E2E_ADMIN_PASSWORD=<admin password> \
npx playwright test
```

Leave the worker count at the configured 2. With 4 workers the Astro dev server
can stall page hydration. Credentialed admin specs skip when the two env vars
are absent. The blog-detail spec skips when the database has no published
posts.
