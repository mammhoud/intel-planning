# plugins.learning

## Purpose
Learning/LMS plugin: courses, modules, lessons, enrollments, progress, quizzes, teaching dashboard.

## Owns
- `models/` — Course/Module/Lesson/Enrollment/Progress/Quiz/Attempt/Answer.
- `views/` — catalog, course detail/watch, enrollment, profile/dashboard, teaching, quizzes.
- `forms/` — enrollment and course description forms.
- `admin.py` / `wagtail_hooks.py` — Unfold admin + Wagtail snippets.
- `fusion.py` / `site.py` — Fusion application registration.
- `api/` — course APIs.
- `management/commands/seed_learning.py` — idempotent seed.

## URLs / namespace
- Root mount: `/learning/` (namespace `learning`)
- Components aggregate: skipped for root-mounted learning (`core.catalogue.ROOT_MOUNTED`)
- Key routes: `catalog`, `course`, `course_watch`, `teaching`, `course_description_edit`, `quiz_submit`

## Installation
1. Ensure app is declared/enabled in `core.catalogue` and `INSTALLED_APPS` (or included via project config).
2. Run migrations:
   ```bash
   python3 manage.py migrate learning
   ```
3. Seed demo data:
   ```bash
   python3 manage.py seed_learning
   ```

## Separation notes
Learning owns course/enrollment/quiz domain; chat references course by FK but does not own course logic.

## PL-136 surfaces (second pass)

- `resolve_video()` (`views/quizzes.py`) serves
  `youtube-nocookie.com/embed/…?rel=0&dnt=1` and
  `player.vimeo.com/video/…?dnt=1` so no tracking cookie is set before play.
- `Quiz.max_attempts_per_day` (migration `0009`) caps attempts per learner in a
  rolling 24h window; `submit_quiz` answers 429 + `Retry-After`. `0` keeps
  attempts unlimited.
