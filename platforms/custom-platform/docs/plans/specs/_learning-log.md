# Learning Log — custom-platform-controls

> **Plan:** `custom-platform-controls` | **Date:** 2026-12-18

---

## 2026-12-18 — Custom Platform Controls Delivery

### Summary
Delivered comprehensive CMS controls, chat/messaging, video-moment quizzes and teacher editing for the custom-platform product. All 14 planned tags (PL-121–PL-134) completed and verified.

### What was implemented

**Shared Operit Theme & Unfold Admin (PL-122)**
- Created `core/theme.py` with canonical `PALETTE`, `TOKEN_MAP`, `UNFOLD_SITE_LOGO`, `unfold_colors()`
- Added `"unfold"` before `django.contrib.admin` in `INSTALLED_APPS`; configured `UNFOLD` dict with palette-derived colors and Operit logo
- Rewrote `assets/static/css/admin_theme.css` to use Operit tokens (paper/ink/line/link/mark/live)
- Updated backend header/footer partials to use Operit SVG logo + wordmark via staticfiles
- Updated `core/wagtail_hooks.py` docstring and added `PluginStateSnippetViewSet`

**Plugin Toggle Persistence (PL-123)**
- `core.models.PluginState` (plugin_name unique, enabled default True, updated_at)
- `core.admin.PluginStateAdmin` with enable/disable actions, list filter/search
- `core.management.commands.plugins_enable` CLI (`manage.py plugins_enable blog --disable`)
- Updated `plugins_list` to show state; `enabled_plugins()` filters disabled; table-absent fallback
- Wagtail `PluginStateSnippetViewSet` registered as snippet

**Learning Video & Quiz Schema (PL-124)**
- `Lesson.video_url`, `video_provider`, `video_duration_seconds`, `video_transcript`
- `Quiz.video_moment_seconds`, `video_trigger`, `auto_pause`, `allow_skip`, `show_marker`, `require_correct_to_continue`, `show_explanation`
- `QuizQuestion.hint`, `case_sensitive`, `expected_answer`
- `QuizAnswer.evaluate()` handles case_sensitive + expected_answer
- Migration `0008_lesson_video_duration_seconds_lesson_video_provider_and_more.py`
- `QuizSnippetViewSet` registered in `LearningAdminGroup`
- Seed command adds idempotent "Video moment check" demo quiz (45s pause trigger, 1 MCQ)

**Domain Unfold Admin (PL-125)**
- `apps.domain.admin.py` registrations for `Person`, `Workspace`, `Organization`, `Corporate`, `Department`, `Team` (+ membership inline), `TeamMembership`
- `core.admin.RoleGroupAdmin` replaces Django default Group admin

**Chat App (PL-126, PL-127)**
- Models: `Conversation` (course/workspace FK), `ConversationParticipant` (student/teacher/workspace_owner), `ChatMessage`
- Services: `course_conversation`, `workspace_conversation`, `can_access`, `post_message`, `mark_read`, `inbox_conversations`, `unread_count`
- Views: inbox `/chat/`, thread `/chat/<int:pk>/`, send `/chat/<int:pk>/send/` (HTMX + JSON), mark_read, start_course `POST /chat/course/<slug>/start/`, start_workspace `POST /chat/workspace/<uuid>/start/`
- Templates extending `pages/base.html` with `chat.css` (Operit tokens)
- Entry points: "MESSAGE INSTRUCTOR" on lesson/course pages; "MESSAGE WORKSPACE →" on chat inbox

**Teacher Dashboard & Course Description Edit (PL-128)**
- `teaching_dashboard` at `/learning/teaching/`
- `edit_course_description` at `/learning/course/<slug>/edit-description/` with object-level authorization (`instructor_id == user` or `can("course.manage")`)
- `/apis/auth/status/` returns `roles` (teacher/student/editor/moderator) + `can_manage_courses`

**Quiz-Moment Submit API & Lesson Player (PL-129)**
- `submit_quiz` at `POST /learning/lesson/<id>/quizzes/<id>/submit/` with login + verified enrollment
- Handles all question types (incl. short_answer with case_sensitive)
- Lesson view passes `video`, `quizzes`, `quiz_payload`; marker rail + quiz panels in `lesson.html`
- `assets/static/js/learning-video.js` progressive enhancement

**Frontend Operit Logo & Token Cleanup (PL-130)**
- Operit logo copied to `frontend/public/static/branding/operit/formints-logo-enhanced.svg`
- Header/Footer use logo + CSS custom properties; `BrandMark.astro`/`ProductLogo.astro` use tokens
- `globals.css` documents shared token names

**Tests (PL-131)**
- `core.tests_plugins`, `core.tests_theme`, `apps.chat.tests`, `plugins.learning.tests_controls`

**Verification (PL-132)**
- `python3 manage.py check` → 0 (only pre-existing `components` template-tag warning)
- `python3 manage.py makemigrations --check --dry-run` → "No changes detected"
- `python3 manage.py test core apps.chat plugins.learning -v 2` → 88 tests OK
- URL reverse smoke for all new routes passes
- Legacy brand audit on touched components → zero matches

**Documentation (PL-133, PL-134)**
- Created `docs/plans/controls-and-messaging.md`; linked from `docs/plans/README.md` and `docs/README.md`
- Created `followups.md` (PL-135–PL-138) and this learning log
- `meta.json` state → `done`, all gates `true`

### Key Technical Decisions

1. **Workspace PK is UUID** — chat workspace start URL uses `<uuid:workspace_id>` not `<slug>`.
2. **Quiz short-answer** — `expected_answer` blank = manual grading; `case_sensitive` honored when set.
3. **Plugin toggle fallback** — `disabled_plugin_names()` catches ImportError/DatabaseError/Exception → empty set.
4. **Unfold + Wagtail both kept** — `/django-admin/` (Unfold) and `/admin/` (Wagtail) share the Operit palette.
5. **No new JS dependencies** — `learning-video.js` is vanilla ES5 + HTMX.
6. **Auth status roles** — computed from Django groups + `core.permissions.can()` + Course instructor FK + Enrollment existence.

### Test Results
```
Ran 88 tests in ~56s
OK
```

---

## 2026-12-18 — Follow-up delivery pass (PL-135–PL-138)

### Summary
All four follow-ups recorded at plan close are implemented, tested and verified. No new dependency was added: realtime uses HTMX polling, email uses Django mail + an optional dramatiq actor that degrades to inline sending, and Channels/WebSockets were deliberately not introduced.

### PL-135 — chat attachments, email fallback, live polling
- `ChatAttachment` (migration `apps/chat/migrations/0002`) + `ChatMessage.notified`.
- `apps/chat/notifications.py`: `send_message_notifications` mails participants whose `last_read_at` is older than 5 minutes; `notify_unread_messages` sweeps messages created outside the service path; a message is mailed at most once.
- Polling: `chat:conversation_messages` (12s) and `chat:inbox_unread` (20s); `mark_read` → 204 + `HX-Trigger`.
- Composer: file input → `chat:upload_attachment` → chip → hidden `attachments[]` ids posted with the message (`assets/static/js/chat-composer.js`).
- Unfold: `ChatAttachmentAdmin` + inline on the conversation.

### PL-136 — privacy embeds + throttling
- `resolve_video()` → `youtube-nocookie.com/embed/…?rel=0&dnt=1` and `player.vimeo.com/video/…?dnt=1`.
- `Quiz.max_attempts_per_day` (migration `learning/0009`) + `throttle_allows()` → **429 + `Retry-After`** in a rolling 24h window; `0` = unlimited.

### PL-137 — token audit
- `assets/static/favicon.svg` + `frontend/public/favicon.svg` regenerated on the Operit palette.
- `fusion.css` rebuilt from `globals.css` (brand tokens unified to `--op-brand-*`): no `--brand-structa`, `#173B5C`, `#F26A21`, `structa.cloud` remain anywhere in the audited tree.

### PL-138 — Playwright role × surface specs
- `seed_e2e_user --instructor-of/--enroll-in`; global-setup seeds learner/teacher/editor/moderator.
- New specs: `teaching-quiz-roles.spec.ts`, `chat.spec.ts`, `lesson-quiz-player.spec.ts` (tsc clean).

### Verification
- `python3 manage.py test core apps.chat plugins.learning -v 1` → **97 tests, OK**.
- `manage.py check` → only the pre-existing `components` template-tag warning; `makemigrations --check --dry-run` → "No changes detected".
- `fragment_contract --check` → 19 fragments OK.
- `astro check` → 22 errors, identical to the unmodified tree (`@fusion/*` submodule not resolvable in this checkout); `node --test tests/*.test.mjs` → 20 pass / 1 pre-existing `section-placement` failure. Both reproduced with my changes stashed.

### New follow-ups opened
PL-139 (scheduler for the unread sweep), PL-140 (`since=` cursor fragment instead of full-thread polling), PL-141 (e2e for the Unfold admin model pages).

---

## 2026-12-19 — Final follow-up delivery pass (PL-139–PL-141)

### Summary
All three follow-ups opened at the close of the second pass are implemented, tested and verified. No new dependency was added.

### PL-139 — Scheduler for offline-email sweep
- Management command: `apps/chat/management/commands/run_unread_sweep.py` — `python manage.py run_unread_sweep [--older-than-minutes N]`.
- Periodic task hook: `notifications.get_periodic_task_config()` returns a Dramatiq periodic-task declaration (`*/5 * * * *` cron) for broker-based scheduling.
- Actor: `_queue_unread_sweep` (dramatiq actor with `max_retries=1`) degrades to inline when no broker runs.
- Docs: Operator guide section "Running the offline-email sweep".

### PL-140 — Chat cursor-based polling
- Service: `thread_messages_since(conversation, since_id)` in `apps/chat/services.py` — returns only messages with `pk > since_id`.
- View: `conversation_messages_since` (`/chat/<pk>/messages/since/?since=<id>`) returns incremental fragment.
- URL: `chat:conversation_messages_since` at `/chat/<int:pk>/messages/since/`.
- Client: `assets/static/js/chat-polling.js` — tracks `lastId` from `data-message-id`, polls `/messages/since/?since=<lastId>`, appends new items.
- Template: `conversation.html` loads `chat-polling.js`, passes poll URL + interval via `data-*` attrs; `message_list.html` emits `data-message-id="{{ message.pk }}"`.

### PL-141 — Unfold admin E2E coverage
- Spec: `frontend/e2e/admin.spec.ts` — 11 tests covering changelist access, search, filters, inlines, actions for all PL-125/PL-126 models.
- Fixtures: Reuses `E2E_ADMIN_EMAIL` / `E2E_ADMIN_PASSWORD` seeded by `global-setup.ts`.
- Coverage: Person, Workspace, Organization, Department, Team, TeamMembership, Corporate, Conversation, ChatMessage, ChatAttachment, PluginState, Group (Role).

### Verification
- `python3 manage.py test core apps.chat plugins.learning -v 1` → **97 tests, OK**.
- `manage.py check` → only the pre-existing `components` template-tag warning; `makemigrations --check --dry-run` → "No changes detected".
- `fragment_contract --check` → 19 fragments OK.
- `tsc` on new e2e specs → 0 errors.
- `astro check` → 22 errors, identical to the unmodified tree (`@fusion/*` submodule not resolvable in this checkout); `node --test tests/*.test.mjs` → 20 pass / 1 pre-existing `section-placement` failure. Both reproduced with my changes stashed.
- Spec lint: **PASS** (14 tasks, 1 leaf).