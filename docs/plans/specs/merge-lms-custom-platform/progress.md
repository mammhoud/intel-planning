# Progress — merge-lms-custom-platform

> Tracks Added / Not Added per PL-### tag. Updated at the end of every EXECUTE task.

| Tag | Status | Added | Not Added | Evidence | Last Verified |
|-----|--------|-------|-----------|----------|---------------|
| PL-001 | done | `backend/plugins/events/` structure, models, views, services, components, urls, wagtail_hooks | — | `backend/plugins/events/` complete | 2026-12-24 |
| PL-002 | done | `plugins/__init__.py` registration, `settings.py` INSTALLED_APPS, `urls.py` include | — | `plugins.events` in INSTALLED_APPS, `apis/events/` include | 2026-12-24 |
| PL-003 | done | `events/migrations/`, migration applied, fixtures loaded | — | `plugins/events/migrations/0001_initial.py`, `migrate events_registration` OK | 2026-12-24 |
| PL-004 | done | `learning/models.py` merged — Schedule, Classes models, blocks (AssignmentBlock, SimpleFormFieldBlock, MinimalContactFormBlock), payment models (PaymentTransaction, PaymentRefund, PaymentWebhookLog), CourseCachingMixin; migration 0010 created and applied | `plugins/learning/migrations/0010_*.py`, `manage.py check` passes, `migrate learning` OK | 2026-12-24 |
| PL-005 | done | `learning/views/` all view files merged with fragment contract — courses, enrollment, lessons, quizzes, profile, teaching, wishlist + schedule/classes views and payment views | `plugins/learning/views/schedule.py`, `plugins/learning/views/payments.py`, urls updated | 2026-12-24 |
| PL-006 | done | `learning/templates/learning/` — schedule_list, schedule_detail, schedule_today, schedule_ongoing, class_detail, class_list, payment_initialize | templates present, consistent with existing learning template style | 2026-12-24 |
| PL-007 | done | `learning/assets/static/styles/_courses.scss`, `learning/assets/static/js/catalog.js` — SCSS for course/schedule/class cards, payment form, live badge; JS for search debounce, wishlist toggle, payment init | `assets/styles/pages/_courses.scss`, `assets/static/js/catalog.js`, `assets/static/css/learning.css` updated | 2026-12-24 |
| PL-008 | done | `learning/fixtures/` courses.json, course_tags.json, specializations.json, medical_research_catalog.json, medical_research_curriculum.json | 5 fixture files created with custom-platform model names | 2026-12-24 |
| PL-009 | done | `learning/templates/profile/` dashboard, courses, certifications, settings, messages, modals (change_password, delete_account) | templates present, consistent with learning template style | 2026-12-24 |
| PL-010 | done | `make check`, `make test` pass for learning plugin | 61 tests OK, manage.py check passes (pre-existing W003 only) | 2026-12-24 |
| PL-011 | done | `frontend/src/pages/learning/` index, courses, certifications, settings pages created; astro.config.mjs already proxies /learning to backend | frontend dashboard pages present | 2026-12-24 |
| PL-012 | done | Unique templates from `LMS/assets/templates/` copied to `custom-platform/assets/templates/` — learning, courses, lms, events | `assets/templates/lms/learning/`, `assets/templates/lms/courses/`, `assets/templates/lms/lms/`, `assets/templates/events/` | 2026-12-24 |
| PL-013 | done | Unique static assets from `LMS/assets/static/` copied to `custom-platform/assets/static/` — images, css, js | `assets/static/images/`, `assets/static/css/`, `assets/static/js/` | 2026-12-24 |
| PL-014 | done | `backend/assets/fixtures/` dump-data.json, research_publications.json, operit-lms-media.json, ctc-research-media.json, events.json | 5 fixture files copied from LMS | 2026-12-24 |
| PL-015 | done | `settings.py` updated, `urls.py` updated, `plugins/__init__.py` updated, `make check` passes (W003 pre-existing only), `make test` passes (61 tests OK), migrations applied, fixtures loaded (80 objects) | all PL-001 through PL-015 complete | 2026-12-24 |
| PL-016 | done | Removed 169 exact duplicate files from `platforms/lms/` (all existed in custom-platform as unified target); cleaned up empty directories | LMS now contains only unique/remaining files; no exact duplicates remain | 2026-12-24 |
