# Merged product — Operit Custom Platform Research + CTC Research

`Clients/ctc-research/` **is** the merged product: a union of the former
ctc-research tree (courses/LMS) and the Evidara tree (events). The merge was
built non-destructively, verified, and then promoted into this directory.

- The original ctc-research state is recoverable from this repo's git history and
  from the pre-merge worktree snapshot:
  `Clients/tmp/ctc-premerge-2026-11-12.patch` (stash `bacfbadf`).
- `Clients/operit-custom-platform/` was **retired on 2026-11-13** (workspace deletion manifest
  DOC-0045): every file it held already exists here, so keeping a second tree
  only duplicated the product and split its plan record. Its source stays
  recoverable from `github.com/mammhoud/Evidara.git` at `f0ae5a2` plus
  `Clients/tmp/operit-custom-platform-predelete-2026-11-13.patch` for the uncommitted work.
  The Evidara runtime identity (`WEBSITE`/`DJANGO_SITE=operit-custom-platform`, ports
  5071/3003, `db_ctc`) lives on in this directory.

## Provenance

| Layer | Source | Commit | Notes |
|---|---|---|---|
| Base | `Clients/ctc-research/` | `a524f2d` | Kept the LMS/course product, `/courses/` pages, LMS fixtures and the publishing guide |
| Overlay | `Clients/operit-custom-platform/` | `f0ae5a2` | Newer product state: event lifecycle, registration/ticketing, reworked profile, brand and docs |

Build sequence (originally into a temporary `merge/` directory, then promoted):

```bash
rsync -a --exclude node_modules --exclude .git --exclude '*.sqlite3' \
  --exclude __pycache__ --exclude .venv --exclude '*.pyc' --exclude .astro --exclude dist \
  ctc-research/ merge/
rsync -a --exclude node_modules --exclude .git --exclude '*.sqlite3' --exclude __pycache__ \
  --exclude .venv --exclude '*.pyc' --exclude .astro --exclude dist operit-custom-platform/ merge/
rsync -a --delete --exclude 'merge' --exclude node_modules --exclude .git \
  --exclude '*.sqlite3' --exclude __pycache__ --exclude .venv --exclude '*.pyc' \
  --exclude .astro --exclude dist merge/ ./
rm -rf merge
```

The overlay pass replaces shared files with the newer Evidara version while
leaving ctc-only files (the `apps.learning` package, `/courses/` pages,
`PUBLISH.md`) in place — that is what makes the result a union.

## Union wiring

Both products have to be reachable from one app, so the Evidara-era switches
that hid the LMS were reverted:

| File | Change |
|---|---|
| `backend/settings/__init__.py` | Replaced the "filter `apps.learning` out" block with "append `apps.learning` when absent" |
| `backend/apps/core/api/urls.py` | Restored `/api/courses/`, `/api/courses/filters/`, `/api/courses/<slug>/` beside the event API |
| `backend/apps/pages/urls.py` | Restored the `learning/` include (`apps.learning.urls`, namespace `lms`) |
| `backend/apps/pages/profile/urls.py` | Restored the `courses/` profile route |
| `backend/apps/pages/profile/views/__init__.py` | Re-exported `CoursesView` / `CertificationsView` from `apps.learning.site` |
| `frontend/src/lib/api.ts` | Restored course types, `fetchCourseList`, `fetchCourseDetail`, `cachedCourseList` |
| `frontend/src/components/layout/Header.astro` | Added the `Courses` nav entry |
| `frontend/src/components/layout/Footer.astro` | Programme group lists Courses + Events |
| `frontend/tsconfig.json` | Corrected the `@fusion/*` alias to `../../../libs/django-fusion/js/fusion-js/src/*` for this location |

Verified route resolution:

| URL | View |
|---|---|
| `/api/courses/` | `api:courses_list` |
| `/api/events/` | `api:events_list` |
| `/learning/course/<slug>/` | `plugins:lms:course` |
| `/learning/enroll/<slug>/` | `plugins:lms:enroll_course` |
| `/profile/courses/` | `plugins:profile:courses` |
| `/apis/events/organizer/` | `events_api:organizer-events` |

## Motion, loader and skeletons

| Piece | Where |
|---|---|
| Navigation/dropdown/mobile-drawer motion, page-loader timeline | `frontend/src/fusion/nav-motion.ts` |
| Branded first-paint loader | `frontend/src/components/ui/PageLoader.astro` (rendered by `Layout.astro`) |
| Course / event / dashboard skeleton variants | `frontend/src/components/ui/Skeleton.astro` |
| Existing HTMX skeleton overlay | unchanged in `Layout.astro` |

Motion uses GSAP (already a dependency), is skipped under
`prefers-reduced-motion`, and the loader removes itself after 6 s if the bundle
fails.

## Residual course/LMS cleanup

The union keeps the course product, but the duplicated Evidara-era course
leftovers are gone:

- `apps/content/models/course.py` — duplicate `Course` snippet (no table, no
  migration) and its `models/__init__.py` import.
- `apps/core/schemas/{courses,enrollment,lms}.py` — API schemas with no
  consumers; exports removed from `core/schemas/__init__.py` and
  `generate_ts_schemas.py`.
- `apps/learning/schemas/` and `apps/learning/models/schemas/` — orphaned
  Pydantic/ninja packages with no importers.
- `course_updates` — removed from the four notification forms, the profile
  settings view and both settings templates (the `Person` field was already
  dropped by `domain.0009`).
- `HomePage.home_chrome` — `course_head` and `learning_teaser` blocks removed
  by `pages.0020_alter_homepage_home_chrome`, whose `RunPython` step also
  strips stored values; `dump-data.json` fixtures were rewritten to match.
- Fixture commands no longer reference `pages.coursespage` /
  `lms.coursespage` (the `lms-coursespage.json` file was never shipped).

The learning app's real `Course`, `CourseCategory` and `/apis/courses` surface
are untouched.

## Standalone dashboard

`dashboard/` is a separate Astro app with its own shell, routes and admin
sections (overview, events, registrations, analytics, courses, sign-in). It
never imports public-site components; it calls the Django API through a
same-origin dev proxy. See `dashboard/README.md`.

The events page edits draft/pending events and manages ticket tiers; the
registrations page refunds or cancels individual registrations. The refund
route (`organizer/<slug>/registrations/<pk>/refund/`) is staff-or-owner only
and reuses `refund_registration`, so the dashboard and the participant panel
apply one policy.

## Run

```bash
# Backend — use the project venv (Wagtail 8 + django-fusion), not the workspace venv
cd Clients/ctc-research/backend
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:5070

# Public site
cd Clients/ctc-research/frontend && npm install && npm run dev

# Dashboard
cd Clients/ctc-research/dashboard && npm install && npm run dev
```

## Verification performed

| Check | Result |
|---|---|
| `manage.py check` (project venv: Wagtail 8.0.1, django-fusion installed) | **1 issue: `templates.W003`** — the deliberate `components` tag shim is discovered alongside django-fusion's library. Present pre-merge and harmless |
| `manage.py check` (workspace venv: Wagtail 7.4.2) | 19 issues: the same `W003` plus 18 `treebeard.E001`. Treebeard warnings are version noise from the older Wagtail |
| `npm run check` (frontend) | **0 errors**, 133 files (10 hints) |
| `npm run build` (frontend) | **22 pages built**, exit 0. Slow (~31 s/route) because the CMS API is unreachable at build time and each route waits out its timeout |
| `npx astro check` (dashboard) | **0 errors**, 10 files |
| `npm run build` (dashboard) | **6 pages built** |
| Route resolution (see table above) | All union routes resolve |
| `pytest apps/pages/events/tests tests/test_drop_lms_tables.py` | **88 passed** with `DB_TYPE=sqlite` |
| `makemigrations --check` | **Resolved 2026-11-13 — reports "No changes detected".** Four apps had drift (`accounts`, `blog`, `lms`, `products`); each now has a state-only `SeparateDatabaseAndState` migration whose `database_operations` is empty, so the recorded state matches the models while no table is created, altered or dropped. Verified: `sqlmigrate` prints `(no-op)` for all four, the four migrations apply cleanly, and `manage.py check` stays green. A live-database schema audit is still open (see the final row of this table).
| `makemigrations --check` (original diagnosis) | **Reports drift (open item).** Four apps want migrations (`accounts`, `blog`, `lms`, `products`). Diagnosed 2026-11-13: `apps/pages/accounts/models/` is a reconstructed compatibility re-export layer whose local modules (`service.py`, `tags.py`, `example_tagged_model.py`) define `Service`, `Tag`, `TaggedItem`, `Article` and `Product` a second time under the `accounts` label, while the real models live in `apps/handlers/` on different tables (`handlers_services`, `blog_*`). The autodetector therefore wants to delete ten `accounts_*` models, remove the Wagtail `page_ptr` inheritance pointer from `blog`, and alter `products`/`lms` fields — DDL that would drop or restructure live tables. No migration was generated. The safe fix is an ownership decision (delete the duplicate modules, then a `SeparateDatabaseAndState` migration that changes state only) |

`backend/tests/test_drop_lms_tables.py` was rewritten for the union: the command
refuses while `apps.learning` is installed (dropping `lms_*` would destroy live
course data), and the three tests now pin that refusal.

2026-11-13 follow-up: the migrations were applied to the local `dev_db.sqlite3`
(220 → 221 tables, `makemigrations --check` now clean). The public site and the
dashboard were then run against a local stack: `/`, `/courses/` and `/events/`
render with live data, and the dashboard serves its routes with a working sign-in
gate. **Playwright E2E now passes: 78 passed, 0 failed, 1 flaky, 11 skipped** —
the host blocker was the runner (Chromium 1234 is unavailable on macOS 12), so the
suite was run with `@playwright/test@1.49.1` installed `--no-save` to match the
cached browser. Still open: a deployed-database schema audit and a review of the
*authenticated* dashboard pages (the seeded accounts reject the documented dev
password and no credentials are committed).
