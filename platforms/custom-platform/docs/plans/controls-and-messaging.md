# Custom Platform Controls — Operator and Developer Guide

> **Plan:** `custom-platform-controls` | **Tags:** PL-121–PL-134 | **Follow-ups:** PL-135–PL-138 (all delivered)
> **Status:** Delivered (all gates closed) | **Date:** 2026-12-18

---

## 1. Overview

This enhancement adds comprehensive CMS controls, chat/messaging, video-moment quizzes and teacher editing to the custom-platform product. The work aligns the Django Unfold admin, Wagtail admin and the public Astro frontend around a single Operit palette and logo.

### What shipped

| Area | Summary | Tags |
|---|---|---|
| **Shared theme & Unfold** | `core/theme.py` palette constants; Unfold `COLORS` + `SITE_LOGO`; Wagtail `admin_theme.css` rewrite; header/footer templates use Operit SVG/wordmark | PL-122 |
| **Plugin toggles** | Persisted `PluginState` model; Unfold admin with enable/disable actions; Wagtail snippet; `plugins_enable` / `plugins_list` CLI; table-absent fallback keeps URLconf working before migration | PL-123 |
| **Learning video & quiz schema** | `Lesson.video_url/provider/duration/transcript`; `Quiz.video_moment_seconds/trigger/auto_pause/allow_skip/show_marker/require_correct/show_explanation/max_attempts_per_day`; `QuizQuestion.hint/case_sensitive/expected_answer`; migrations `0008`/`0009`; seed demo quiz | PL-124, PL-136 |
| **Domain Unfold admin** | Registrations for `Person`, `Workspace`, `Organization`, `Corporate`, `Department`, `Team`, `TeamMembership`, `Group` (role groups) with filters, search, autocomplete, inlines | PL-125 |
| **Chat app** | `Conversation` (course/workspace), `ConversationParticipant` (student/teacher/workspace_owner), `ChatMessage`, `ChatAttachment`; services incl. `course_conversation`, `workspace_conversation`, `post_message`, `mark_read`, `inbox_conversations`, `unread_count`, `thread_messages`, attachments; Unfold admin | PL-126, PL-135 |
| **Chat views & HTMX** | Inbox `/chat/`, thread `/chat/<int:pk>/`, course start `POST /chat/course/<slug>/start/`, workspace start `POST /chat/workspace/<uuid>/start/`, send `POST /chat/<int:pk>/send/`, upload `POST /chat/<int:pk>/upload/`, mark read, polled thread/unread fragments; message-instructor CTA on lesson/course pages | PL-127, PL-135 |
| **Teacher dashboard & editing** | `/learning/teaching/` lists instructor/manager courses; `/learning/course/<slug>/edit-description/` with object-level authorization (`instructor_id == user` or `can("course.manage")`); form for `short_description` + `description`; learner nav includes Teaching tab | PL-128 |
| **Quiz-moment submit API** | `POST /learning/lesson/<id>/quizzes/<id>/submit/` with enrollment check + attempt throttling; `QuizAttempt`/`QuizAnswer` creation; all question types evaluated; `case_sensitive` honored; `show_explanation` toggle; provider-aware video player + marker rail + quiz panel; `learning-video.js` | PL-129, PL-136 |
| **Frontend tokens & logo** | Operit logo in `frontend/public/static/branding/operit/formints-logo-enhanced.svg`; Header/Footer use logo + CSS custom properties; `BrandMark.astro`/`ProductLogo.astro` use tokens; `globals.css` documents shared token names; favicons regenerated; `fusion.css` rebuilt | PL-130, PL-137 |
| **E2E role matrix** | `e2e/teaching-quiz-roles.spec.ts`, `e2e/chat.spec.ts`, `e2e/lesson-quiz-player.spec.ts` + `seed_e2e_user --instructor-of/--enroll-in` | PL-138 |

---

## 2. Admin Controls

### Django Unfold (`/django-admin/`)

| Model | App | Key Features |
|---|---|---|
| `PluginState` | `core` | Enable/disable actions; list filter/search; Wagtail snippet mirror |
| `Course` | `learning` | Levels/published/featured badges; enrollment count; fieldsets |
| `Module` / `Lesson` | `learning` | Lesson has the video fieldsets + resources inline |
| `Quiz` | `learning` | Video-moment + grading fieldsets; question inline; throttling documented |
| `Enrollment` / `Review` / `Certificate` / `CourseEnrollmentLead` | `learning` | Status/progress/rating filters; autocomplete |
| `CourseTag` / `Specialization` | `learning` | Slug prepopulate; order/active |
| `Person` | `shared` | Full name/email/user/industry/type/status search; autocomplete user |
| `Workspace` | `shared` | Name/module/company/creator/is_active filters; autocomplete creator/company; site M2M |
| `Organization` | `shared` | Industry/type/size/country/active filters; slug prepopulate |
| `Department` | `shared` | Name/code/company/function; autocomplete company/parent |
| `Team` | `shared` | Type/status/department/leader; membership inline |
| `TeamMembership` | `shared` | Person/team/role/status/primary/allocation; autocomplete |
| `Group` | `core` (replaces Django default) | Member count; `filter_horizontal` permissions |
| `Conversation` | `chat` | Subject/course/workspace/archived; participant/message inlines |
| `ChatMessage` | `chat` | Conversation/sender/read_by/notified; list filters |
| `ChatAttachment` | `chat` | File/name/type/size; inline on the conversation |

### Wagtail Admin (`/admin/`)

- `PluginState` registered as snippet under **Core > Plugin states**
- `Quiz` registered as snippet under **Learning > Quizzes** with moment/trigger options in list display

---

## 3. Video-Moment Quiz System

### Model additions (migrations `plugins/learning/migrations/0008…`, `0009…`)

```python
# Lesson
video_url = models.URLField(blank=True)
video_provider = models.CharField(choices=[auto-detect,youtube,vimeo,html5 media url], default="auto")
video_duration_seconds = models.PositiveIntegerField(default=0)
video_transcript = models.TextField(blank=True)

# Quiz
video_moment_seconds = models.PositiveIntegerField(default=0)
video_trigger = models.CharField(choices=[pause,badge,end], default="pause")
auto_pause = models.BooleanField(default=True)
allow_skip = models.BooleanField(default=True)
show_marker = models.BooleanField(default=True)
require_correct_to_continue = models.BooleanField(default=False)
show_explanation = models.BooleanField(default=True)
max_attempts_per_day = models.PositiveIntegerField(default=0)   # PL-136

# QuizQuestion
hint = models.CharField(max_length=300, blank=True)
case_sensitive = models.BooleanField(default=False)
expected_answer = models.CharField(max_length=500, blank=True)
```

### Privacy embeds (PL-136)

```python
resolve_video(lesson)
# youtube → https://www.youtube-nocookie.com/embed/<id>?rel=0&dnt=1
# vimeo   → https://player.vimeo.com/video/<id>?dnt=1
# else    → the URL itself, rendered in an HTML5 <video>
```

### Attempt throttling (PL-136)

- `Quiz.max_attempts_per_day = 0` (default) → unlimited attempts.
- `> 0` → attempts per learner in a rolling 24h window; `submit_quiz` answers
  **429 + `Retry-After`** (seconds until the oldest counted attempt expires).

### Seed demo quiz

`manage.py seed_learning` creates an idempotent "Video moment check" quiz on the first lesson of the flagship course (`ship-django-products`):
- `video_moment_seconds=45`, `video_trigger=pause`, one multiple-choice question with 2 choices
- Does not alter module/lesson counts (4 modules, 12 lessons)

### Lesson page rendering

`lesson.html` renders:
- Provider-aware video player (`iframe` for YouTube/Vimeo, `<video>` for HTML5)
- Marker rail (buttons with `data-quiz-marker` at each quiz's moment)
- Quiz panels with `data-auto-pause`, `data-allow-skip`, `data-require-correct`
- Serialized quiz payload in `<script type="application/json" id="lesson-quiz-data">`

### Client-side behaviour (`assets/static/js/learning-video.js`)

- Panels with `video_trigger="pause"` and moment > 0 start hidden (`.is-awaiting`)
- When HTML5 `<video>` `timeupdate` reaches `video_moment_seconds`, panel opens
- `auto_pause=true` pauses the video; marker clicks open panel immediately
- `allow_skip=false` prevents dismissing; `require_correct_to_continue` blocks video resume until passed
- HTMX `POST /learning/lesson/<id>/quizzes/<id>/submit/` returns result fragment or JSON

### Quiz submit API

```
POST /learning/lesson/<lesson_id>/quizzes/<quiz_id>/submit/
Content-Type: application/x-www-form-urlencoded
```

**Request body** (per question):
- `question_<pk>` = choice pk (single)
- `question_<pk>` = list of choice pks (multiple_select)
- `question_<pk>` = text answer (short_answer)

**Response** (JSON or HTMX fragment):
```json
{
  "quiz": 1,
  "attempt_id": "ATT-A1B2C3D4E5F6",
  "score": 85.0,
  "passed": true,
  "points_earned": 17,
  "points_possible": 20,
  "questions": [
    {"id": 1, "is_correct": true, "points_awarded": 2, "explanation": "…"}
  ]
}
```

**Authorization**: requires login + verified enrollment (`has_verified_payment`) → 403 otherwise; throttled quizzes answer 429 + `Retry-After`.

---

## 4. Chat & Messaging

### Models

| Model | Key Fields |
|---|---|
| `Conversation` | `workspace` FK (nullable), `course` FK (nullable), `subject`, `created_by`, `is_archived`, `last_message_at` |
| `ConversationParticipant` | `conversation`, `user`, `role` (student/teacher/workspace_owner), `last_read_at` |
| `ChatMessage` | `conversation`, `sender`, `body`, `read_by` M2M, `notified`, `created_at` |
| `ChatAttachment` (PL-135) | `conversation`, `message` (nullable until send), `uploaded_by`, `file`, `original_name`, `content_type`, `size` |

### Services (`apps.chat.services`)

| Function | Purpose |
|---|---|
| `course_conversation(course, user)` | Get/create learner↔instructor thread; adds instructor as teacher |
| `workspace_conversation(workspace, user)` | Get/create workspace thread; adds creator/requester as workspace_owner |
| `can_access(user, conversation)` | True for staff or participant |
| `post_message(conversation, user, body)` | Validates access + non-blank; updates `last_message_at`; queues the offline notification |
| `mark_read(conversation, user)` | Updates participant `last_read_at` + bulk `read_by` through rows |
| `inbox_conversations(user)` | Conversations user participates in, ordered by `last_message_at` |
| `unread_count(user)` | Unread messages across all user conversations |
| `thread_messages(conversation)` | Messages with sender + attachments prefetched (polled fragment) |
| `add_attachment` / `attach_to_message` / `attach_to_message_for_request` | Attachment upload, binding and the "ids posted with a message" path (PL-135) |

### URLs & Views

| Name | Method | Path | Notes |
|---|---|---|---|
| `chat:inbox` | GET | `/chat/` | Lists conversations + workspace start buttons; unread badge polls `chat:inbox_unread` |
| `chat:conversation` | GET | `/chat/<int:pk>/` | Thread with messages; marks read on open |
| `chat:conversation_messages` | GET | `/chat/<int:pk>/messages/` | Thread fragment polled every 12s (PL-135) |
| `chat:inbox_unread` | GET | `/chat/unread/` | Unread badge fragment polled every 20s (PL-135) |
| `chat:send_message` | POST | `/chat/<int:pk>/send/` | HTMX fragment + JSON fallback; accepts `attachments[]` ids |
| `chat:mark_read` | POST | `/chat/<int:pk>/read/` | 204 + `HX-Trigger: chat:read` (HTMX) or JSON unread count |
| `chat:upload_attachment` | POST | `/chat/<int:pk>/upload/` | Participant-only upload, 20 MB / type allow-list (PL-135) |
| `chat:start_course` | POST | `/chat/course/<slug>/start/` | Requires enrollment; redirects to thread |
| `chat:start_workspace` | POST | `/chat/workspace/<uuid>/start/` | Redirects to thread |

### Entry points

- **Lesson page**: "MESSAGE INSTRUCTOR" button (form POST → `chat:start_course`) when `course.instructor` exists
- **Course detail**: "MESSAGE INSTRUCTOR" when enrolled + instructor exists
- **Chat inbox**: "MESSAGE WORKSPACE →" button per active workspace

### Email fallback (PL-135)

`apps/chat/notifications.py`:
- `send_message_notifications(message_id)` — mails participants whose `last_read_at` is older than `NOTIFY_DELAY_MINUTES = 5`; sets `notified` so a message is mailed once.
- `notify_unread_messages(older_than_minutes=…)` — bulk sweep for messages created outside the service path.
- `queue_message_notifications` — optional dramatiq actor; degrades to an inline send when no broker is running.

---

## 5. Teacher Dashboard & Course Description Editing

### Teaching dashboard (`/learning/teaching/`)

- Lists courses where `course.instructor == request.user` OR `can(user, "course.manage")`
- For managers: all courses with instructor name
- Each card: course title, lesson count, "EDIT DESCRIPTION" + "VIEW COURSE" buttons
- Added to learner nav as **04 TEACHING** tab

### Course description edit (`/learning/course/<slug>/edit-description/`)

- `CourseDescriptionForm` with `short_description` (textarea, 3 rows) and `description` (RichText, 10 rows)
- Authorization: `course.instructor_id == user.id` OR `can(user, "course.manage")` → 403 otherwise
- POST saves and redirects (HTMX: `HX-Redirect`); GET renders form
- Links from course detail (when authorized) and teaching dashboard

### Role awareness (`/apis/auth/status/`)

```json
{
  "authenticated": true,
  "user": {"email": "...", "display": "...", "avatar_url": "..."},
  "learning": {...},
  "modules": [...],
  "roles": ["teacher", "student", "editor"],
  "can_manage_courses": true
}
```

- `teacher` when `Course.objects.filter(instructor=user).exists()`
- `student` when `Enrollment.objects.filter(user=user).exists()`
- `editor` when `user_has_role(user, "Editor")` OR `can(user, "course.manage")`
- `moderator` when `user_has_role(user, "Moderator")` OR staff/superuser
- `can_manage_courses` = `can(user, "course.manage")`

---

## 6. Shared Operit Palette & Logo Contract

### Backend: `core/theme.py`

```python
PALETTE = {
    "paper": "#FCFCFA", "ink": "#1A1917", "muted": "#6F6D66", "line": "#E6E3DA",
    "card": "#FFFFFF", "link": "#0B57D0", "link_dark": "#0A49AF", "mark": "#FFE14D",
    "live": "#1E9E50", "brand_operit": "#3646A8",
}
UNFOLD_SITE_LOGO = "/static/branding/operit/formints-logo-enhanced.svg"
def unfold_colors() -> dict: ...   # Unfold COLORS built from PALETTE
```

### Frontend: `frontend/src/styles/globals.css`

```css
:root {
  --op-paper: 46 25% 98%;        /* #FCFCFA */
  --op-ink: 40 6% 10%;           /* #1A1917 */
  --op-muted: 45 5% 44%;         /* #6F6D66 */
  --op-line: 45 14% 88%;         /* #E6E3DA */
  --op-card: 48 33% 100%;        /* #FFFFFF */
  --op-link: 217 91% 43%;        /* #0B57D0 */
  --op-link-dark: 218 91% 34%;   /* #0A49AF */
  --op-mark: 48 100% 60%;        /* #FFE14D */
  --op-live: 144 68% 37%;        /* #1E9E50 */
  --op-brand-operit: 238 55% 44%; /* #3646A8 */
  /* ...dark overrides... */
}
.product-logo[data-brand="operit"] { color: hsl(var(--op-brand-operit)); … }
```

### Logo asset

- Source: `backend/assets/static/branding/operit/formints-logo-enhanced.svg`
- Frontend copy: `frontend/public/static/branding/operit/formints-logo-enhanced.svg`
- Unfold/Wagtail/admin: `{% static 'branding/operit/formints-logo-enhanced.svg' %}`
- Favicons: `assets/static/favicon.svg` + `frontend/public/favicon.svg` use ink `#1A1917`, brand `#3646A8`, mark `#FFE14D`

---

## 7. Verification Commands

```bash
# Backend (from platforms/custom-platform/backend)
python3 manage.py check
python3 manage.py makemigrations --check --dry-run
python3 manage.py test core apps.chat plugins.learning -v 1   # 97 tests, OK

# Static logo finder
python3 -c "from django.contrib.staticfiles import finders; print(finders.find('branding/operit/formints-logo-enhanced.svg'))"

# URL reverse smoke
python3 -c "
from django.urls import reverse
print(reverse('chat:inbox'))
print(reverse('chat:start_course', kwargs={'slug':'ship-django-products'}))
print(reverse('chat:start_workspace', kwargs={'workspace_id':'00000000-0000-0000-0000-000000000000'}))
print(reverse('learning:teaching'))
print(reverse('learning:quiz_submit', kwargs={'lesson_id':1,'quiz_id':1}))
"

# Fragment contract
python3 manage.py fragment_contract --check

# Frontend (from frontend/)
./node_modules/.bin/astro check        # 22 pre-existing @fusion/* errors, unchanged
./node_modules/.bin/tailwindcss -i src/styles/globals.css -o ../assets/static/css/fusion.css --minify
node --import ./tests/loader.mjs --test tests/*.test.mjs   # 20 pass / 1 pre-existing fail

# Legacy brand audit
rg -n "173B5C|F26A21|structa\.cloud" frontend/src frontend/public assets/static
```

---

## 8. Related Files

### Core theme & admin
- `backend/core/theme.py` — palette constants, `unfold_colors()`, `UNFOLD_SITE_LOGO`
- `backend/settings.py` — `"unfold"` in `INSTALLED_APPS`, `UNFOLD` dict
- `backend/assets/static/css/admin_theme.css` — Wagtail admin CSS using Operit tokens
- `backend/core/models.py` — `PluginState` model
- `backend/core/admin.py` — `PluginStateAdmin`, `RoleGroupAdmin`
- `backend/core/management/commands/plugins_enable.py` — CLI toggle
- `backend/core/management/commands/plugins_list.py` — CLI list with state
- `backend/core/wagtail_hooks.py` — `PluginStateSnippetViewSet`, `QuizSnippetViewSet`

### Learning video & quizzes
- `backend/plugins/learning/models/courses/specification.py` — `Lesson` video fields
- `backend/plugins/learning/models/quiz.py` — `Quiz` moment/trigger/throttle, `QuizQuestion` hint/case/expected
- `backend/plugins/learning/admin.py` — Unfold `CourseAdmin`/`LessonAdmin`/`QuizAdmin` + inlines
- `backend/plugins/learning/views/lessons.py` — `course_watch` passes `video`, `quizzes`, `quiz_payload`
- `backend/plugins/learning/views/quizzes.py` — `submit_quiz` + `resolve_video` + throttling
- `backend/plugins/learning/templates/learning/lesson.html` — video player, markers, quiz panels
- `backend/plugins/learning/templates/learning/fragments/quiz_panel.html` — form fragment
- `backend/plugins/learning/templates/learning/fragments/quiz_result.html` — result fragment
- `backend/assets/static/js/learning-video.js` — client-side trigger logic
- `backend/assets/static/css/learning.css` — video/quiz styles
- `backend/plugins/learning/management/commands/seed_learning.py` — idempotent demo quiz

### Domain admin
- `backend/apps/domain/admin.py` — Unfold `ModelAdmin` for Person/Workspace/Org/Corp/Dept/Team/Membership

### Chat
- `backend/apps/chat/models.py` — Conversation/Participant/Message/Attachment
- `backend/apps/chat/services.py` — service functions
- `backend/apps/chat/notifications.py` — offline email fallback (PL-135)
- `backend/apps/chat/admin.py` — Unfold admin with inlines
- `backend/apps/chat/views.py` — inbox, thread, send, upload, mark_read, start_*
- `backend/apps/chat/urls.py` — URL patterns with `chat` namespace
- `backend/apps/chat/templates/chat/*.html` — templates extending `pages/base.html`
- `backend/assets/static/css/chat.css`, `backend/assets/static/js/chat-composer.js`

### Teacher editing
- `backend/plugins/learning/views/teaching.py` — `teaching_dashboard`, `edit_course_description`, `can_manage_course`
- `backend/plugins/learning/forms/course.py` — `CourseDescriptionForm`
- `backend/plugins/learning/templates/learning/teaching.html` — dashboard template
- `backend/plugins/learning/templates/learning/course_description_form.html` — edit form
- `backend/plugins/learning/urls.py` — teaching + edit-description routes
- `backend/apps/pages/api.py` — `auth_status_api` with `roles` + `can_manage_courses`

### Frontend branding
- `frontend/public/static/branding/operit/formints-logo-enhanced.svg` — copied logo
- `frontend/src/components/layout/Header.astro`, `Footer.astro` — logo + tokens
- `frontend/src/components/ui/BrandMark.astro` — token-based SVG
- `frontend/src/components/ui/ProductLogo.astro` — crest → operit fallback
- `frontend/src/styles/globals.css` — shared token names documented
- `frontend/public/favicon.svg`, `assets/static/favicon.svg` — Operit palette

### E2E & seeding
- `frontend/e2e/global-setup.ts` — learner/teacher/editor/moderator fixtures
- `backend/core/management/commands/seed_e2e_user.py` — `--instructor-of` / `--enroll-in`
- `frontend/e2e/teaching-quiz-roles.spec.ts`, `chat.spec.ts`, `lesson-quiz-player.spec.ts`

### Tests
- `backend/core/tests_plugins.py` — plugin toggle, admin, CLI
- `backend/core/tests_theme.py` — palette/logo/admin registrations, CSS token docs
- `backend/apps/chat/tests.py` — conversation access, HTMX, attachments, notifications, polling
- `backend/plugins/learning/tests_controls.py` — video/quiz/throttling/teacher/auth_status

---

## 9. Follow-up delivery (second pass)

The four follow-ups recorded at plan close were all delivered on 2026-12-18.

### 9.1 PL-135 — chat attachments, email fallback and live polling

| Piece | Where | Notes |
|---|---|---|
| `ChatAttachment` model | `apps/chat/models.py` + `migrations/0002` | file + original name + type + size; `is_image`, `human_size` helpers |
| Upload endpoint | `POST /chat/<int:pk>/upload/` (`chat:upload_attachment`) | participants only; 20 MB cap + type allow-list at the service boundary |
| Composer | `apps/chat/templates/chat/fragments/message_form.html` + `assets/static/js/chat-composer.js` | file input, upload → chip → hidden `attachments[]` ids posted with the message |
| Email fallback | `apps/chat/notifications.py` | `send_message_notifications` (offline rule: `last_read_at` older than 5 min), `notify_unread_messages` sweep, `notified` flag so each message is mailed at most once, optional dramatiq actor that degrades inline |
| Live updates | `chat:conversation_messages` (polled 12s) + `chat:inbox_unread` (polled 20s) | HTMX `hx-trigger="every …s"` — no Channels/WebSockets dependency |
| Admin | `ChatAttachmentAdmin` + `ChatAttachmentInline` in `apps/chat/admin.py` | |

### 9.2 PL-136 — privacy embeds and quiz throttling

- `resolve_video()` now returns `https://www.youtube-nocookie.com/embed/<id>?rel=0&dnt=1` and `https://player.vimeo.com/video/<id>?dnt=1`.
- `Quiz.max_attempts_per_day` (migration `learning.0009`) caps attempts per learner in a rolling 24h window; `submit_quiz` answers **429 + `Retry-After`**. `0` (the default) keeps attempts unlimited.

### 9.3 PL-137 — token audit

- Regenerated `assets/static/favicon.svg` and `frontend/public/favicon.svg` on the Operit palette.
- `globals.css` brand tokens unified to `--op-brand-*` (house brand `operit`) and `fusion.css` was rebuilt with the project's Tailwind CLI, so the compiled CSS carries no `--brand-structa`, `#173B5C`, `#F26A21` or `structa.cloud`.
- `rg -n "#173B5C|#F26A21|structa\.cloud" assets/static/css/fusion.css frontend/public/favicon.svg frontend/src` → no matches.

### 9.4 PL-138 — Playwright role × surface specs

- `frontend/e2e/global-setup.ts` seeds learner (enrolled), teacher (`--instructor-of` + enrolled), editor (`--role Editor`) and moderator; new `seed_e2e_user` options `--instructor-of` / `--enroll-in`.
- `frontend/e2e/teaching-quiz-roles.spec.ts`, `frontend/e2e/chat.spec.ts`, `frontend/e2e/lesson-quiz-player.spec.ts` cover anonymous redirect, learner 403, instructor save, editor manage-without-owning, moderator gate, `auth_status` role flags, chat start/post/attachment, and the lesson player/quiz submit.

### 9.5 New follow-ups opened

| ID | Item | Priority |
|---|---|---|
| PL-139 | `notify_unread_messages` needs a scheduler entry on a real deployment | P3 |
| PL-140 | Chat polling re-renders the whole thread; add a `since=` cursor fragment | P3 |
| PL-141 | E2E does not cover the Unfold admin model pages yet | P3 |

---

## 10. Tags

| Tag | Task | Status |
|---|---|---|
| PL-121 | Baseline paths/checks/tests | ✅ |
| PL-122 | Unfold/Wagtail/theme/logo alignment | ✅ |
| PL-123 | Plugin toggles (model/admin/CLI/Wagtail) | ✅ |
| PL-124 | Lesson video + Quiz moment schema | ✅ |
| PL-125 | Domain Unfold admin registrations | ✅ |
| PL-126 | Chat app models/services/admin/migration | ✅ |
| PL-127 | Chat views/URLs/HTMX/templates/entry points | ✅ |
| PL-128 | Teacher dashboard + course description edit + roles | ✅ |
| PL-129 | Quiz submit API + lesson video/quiz player UI | ✅ |
| PL-130 | Frontend Operit logo + token cleanup | ✅ |
| PL-131 | Automated tests (admin/plugins/quiz/chat/teacher) | ✅ |
| PL-132 | Full verification (check/migrate/tests/frontend) | ✅ |
| PL-133 | Documentation (this guide + README links) | ✅ |
| PL-134 | Follow-ups + learning log + gates | ✅ |
| PL-135 | Chat attachments + email fallback + live polling | ✅ |
| PL-136 | Privacy embeds + quiz attempt throttling | ✅ |
| PL-137 | Token audit (favicons, `--op-brand-*`, rebuilt CSS) | ✅ |
| PL-138 | Playwright role × surface specs | ✅ |

---

## 11. Second-pass verification commands

```bash
cd platforms/custom-platform/backend
python3 manage.py check
python3 manage.py makemigrations --check --dry-run
python3 manage.py test core apps.chat plugins.learning -v 1   # 97 tests, OK

cd ../frontend
./node_modules/.bin/astro check        # 22 pre-existing @fusion/* errors, unchanged
./node_modules/.bin/tsc --noEmit --skipLibCheck e2e/chat.spec.ts e2e/teaching-quiz-roles.spec.ts e2e/lesson-quiz-player.spec.ts
./node_modules/.bin/tailwindcss -i src/styles/globals.css -o ../assets/static/css/fusion.css --minify
node --import ./tests/loader.mjs --test tests/*.test.mjs   # 20 pass / 1 pre-existing fail
```

Second-pass backend totals: **97 tests, all green**; the only failures anywhere are the pre-existing `section-placement.test.mjs` node test and the pre-existing 22 `@fusion/*` astro-check errors, both reproduced on unmodified code.

---

## 12. Completion Gates

| Gate | Requirement | Evidence |
|---|---|---|
| G1 | Use case approved | `usecase.md` written; meta state `designed` |
| G2 | Plan self-contained | `lint_plan.py` → PASS |
| G3 | Agent/path impact complete | `agent-impact.md` Before/After |
| G4 | Documentation impact complete | `docs-impact.md` targets named |
| G5 | Every task verified | All tags ✅; commands above |
| G6 | Docs refactored/enhanced | This guide + README links |
| G7 | Follow-ups recorded | `followups.md` PL-135–PL-138 delivered; PL-139–PL-141 opened |
| G8 | Learning log appended | `_learning-log.md` entries |

---

*Document generated from `custom-platform-controls` spec — AI-generated, review needed.*