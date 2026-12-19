# Features Updated — Custom Platform (Operit POS/CRM)

> **Version:** 2.0.0  
> **Release Date:** 2026-12-19  
> **Branch:** `master` (commit `ba7a949`)

---

## Overview

This release delivers comprehensive CMS controls, chat/messaging, video-moment quizzes, and teacher editing capabilities across the Custom Platform product. All work aligns the Django Unfold admin, Wagtail admin, and public Astro frontend around a single Operit palette and logo.

---

## Feature Matrix

| Feature Area | Component | Status | Key Changes |
|-------------|-----------|--------|-------------|
| **Theme & Branding** | Operit Palette | ✅ | Unified tokens across Django/Wagtail/Astro |
| **Plugin System** | Persistent Toggles | ✅ | `PluginState` model + CLI + Wagtail |
| **Learning/LMS** | Video-Moment Quizzes | ✅ | Moment triggers, throttling, privacy embeds |
| **Domain Admin** | Unfold Registrations | ✅ | 11 models registered |
| **Chat/Messaging** | Course/Workspace Chat | ✅ | Attachments, email fallback, polling |
| **Teacher Tools** | Dashboard + Edit | ✅ | Object-level auth, role flags |
| **Frontend** | Operit Logo + Tokens | ✅ | Logo copied, hexes removed |
| **Testing** | Automated Coverage | ✅ | 97 tests (88+9 new) |

---

## Detailed Feature Updates

### 1. Shared Operit Theme & Unfold Admin (PL-122)

**Files:**
- `backend/core/theme.py` — New canonical palette (`PALETTE`, `TOKEN_MAP`, `unfold_colors()`)
- `backend/settings.py` — `"unfold"` in `INSTALLED_APPS`, `UNFOLD` dict with palette-derived colors
- `assets/static/css/admin_theme.css` — Rewritten with Operit tokens
- `backend/apps/pages/templates/pages/partials/{header,footer}.html` — Operit SVG logo

**Palette Constants:**
```python
PALETTE = {
    "paper": "#FCFCFA",      # Warm technical paper
    "ink": "#1A1917",        # Ink
    "muted": "#6F6D66",      # Secondary text
    "line": "#E6E3DA",       # Hairline rules
    "card": "#FFFFFF",       # Card/overlay sheet
    "link": "#0B57D0",       # Browser-link blue
    "link_dark": "#0A49AF",  # Hover state
    "mark": "#FFE14D",       # Marker yellow
    "live": "#1E9E50",       # Server "OK" green
    "brand_operit": "#3646A8", # Indigo house brand
}
```

**Verification:** `rg -n "173B5C|F26A21|structa\.cloud"` → zero matches in audited tree.

---

### 2. Plugin Toggle Persistence (PL-123)

**Files:**
- `backend/core/models.py` — `PluginState` model (plugin_name, enabled, updated_at)
- `backend/core/admin.py` — `PluginStateAdmin` with enable/disable actions
- `backend/core/management/commands/plugins_enable.py` — CLI toggle
- `backend/core/management/commands/plugins_list.py` — State-aware listing
- `backend/core/wagtail_hooks.py` — `PluginStateSnippetViewSet`

**Key Features:**
- Missing row = enabled (fresh DB keeps full catalogue)
- Table-absent fallback keeps URLconf working before migration
- Wagtail snippet for editorial plugin management

```bash
# Usage
python manage.py plugins_list
python manage.py plugins_enable blog --disable
python manage.py plugins_enable blog
```

---

### 3. Learning Video & Quiz Schema (PL-124, PL-136)

**Models Extended (`plugins/learning/models/`):**

```python
# Lesson - Video fields
video_url = models.URLField(blank=True)
video_provider = models.CharField(choices=[auto,youtube,vimeo,html5], default="auto")
video_duration_seconds = models.PositiveIntegerField(default=0)
video_transcript = models.TextField(blank=True)

# Quiz - Moment/trigger options
video_moment_seconds = models.PositiveIntegerField(default=0)
video_trigger = models.CharField(choices=[pause,badge,end], default="pause")
auto_pause = models.BooleanField(default=True)
allow_skip = models.BooleanField(default=True)
show_marker = models.BooleanField(default=True)
require_correct_to_continue = models.BooleanField(default=False)
show_explanation = models.BooleanField(default=True)
max_attempts_per_day = models.PositiveIntegerField(default=0)  # PL-136

# QuizQuestion
hint = models.CharField(max_length=300, blank=True)
case_sensitive = models.BooleanField(default=False)
expected_answer = models.CharField(max_length=500, blank=True)  # Short-answer grading
```

**Migrations:**
- `0007_quiz_quizattempt_quizquestion_quizchoice_quizanswer_and_more.py`
- `0008_lesson_video_duration_seconds_lesson_video_provider_and_more.py`
- `0009_quiz_max_attempts_per_day.py`

**Privacy Embeds (PL-136):**
```python
# resolve_video() in views/quizzes.py
youtube → https://www.youtube-nocookie.com/embed/<id>?rel=0&dnt=1
vimeo   → https://player.vimeo.com/video/<id>?dnt=1
```

**Quiz Throttling (PL-136):**
```python
# throttle_allows() in views/quizzes.py
max_attempts_per_day = 0  # Unlimited (default)
> 0 → 429 + Retry-After (rolling 24h window per learner)
```

---

### 4. Domain Unfold Admin (PL-125)

**Registered Models (`apps/domain/admin.py`):**

| Model | App | Key Features |
|-------|-----|--------------|
| `Person` | `shared` | Name/email/user/industry/type/status search; autocomplete user |
| `Workspace` | `shared` | Name/module/company/creator/is_active filters; autocomplete; site M2M |
| `Organization` | `shared` | Industry/type/size/country/active filters; slug prepopulate |
| `Department` | `shared` | Name/code/company/function; autocomplete company/parent |
| `Team` | `shared` | Type/status/department/leader; membership inline |
| `TeamMembership` | `shared` | Person/team/role/status/primary/allocation; autocomplete |
| `Corporate` | `shared` | Workspace inline; industry/website search |

**Role Group Admin (`core/admin.py`):**
- Replaces Django default `Group` admin
- `member_count` display, `filter_horizontal` permissions

---

### 5. Chat & Messaging (PL-126, PL-127, PL-135, PL-140)

**Models (`apps/chat/models.py`):**
- `Conversation` — course/workspace FK, subject, created_by, archived, last_message_at
- `ConversationParticipant` — role (student/teacher/workspace_owner), last_read_at
- `ChatMessage` — sender, body, read_by M2M, notified flag
- `ChatAttachment` (PL-135) — file, original_name, content_type, size, is_image, human_size

**Services (`apps/chat/services.py`):**
- `course_conversation()` — learner↔instructor thread
- `workspace_conversation()` — workspace owner/requester thread
- `post_message()` — validates access + non-blank; queues notification
- `mark_read()` — updates participant + bulk read_by through rows
- `thread_messages()` / `thread_messages_since()` (PL-140)
- `add_attachment()`, `attach_to_message()`, `attach_to_message_for_request()`

**Views (`apps/chat/views.py`):**
- `inbox` (`/chat/`) — conversations + workspace start buttons
- `conversation_detail` (`/chat/<int:pk>/`) — thread + marks read
- `conversation_messages` (`/chat/<int:pk>/messages/`) — 12s polling
- `conversation_messages_since` (`/chat/<int:pk>/messages/since/?since=<id>`) — cursor fragment (PL-140)
- `inbox_unread` (`/chat/unread/`) — 20s polling badge
- `send_message` — HTMX fragment + JSON; accepts `attachments[]` ids
- `upload_attachment` — participant-only, 20 MB cap, type allow-list
- `start_course` / `start_workspace` — enrollment-gated

**Notifications (`apps/chat/notifications.py` — PL-135, PL-139):**
- `send_message_notifications()` — emails offline participants (>5 min)
- `notify_unread_messages()` — bulk sweep, `notified` dedup
- `queue_message_notifications()` — optional dramatiq actor
- `run_unread_sweep` command + `get_periodic_task_config()` for cron

**Client (`assets/static/js/chat-polling.js` — PL-140):**
- Tracks `lastId` from `data-message-id`
- Polls `/messages/since/?since=<lastId>` every 12s
- Appends only new items (no full re-render)

---

### 6. Teacher Dashboard & Course Editing (PL-128)

**Views (`plugins/learning/views/teaching.py`):**
- `teaching_dashboard` (`/learning/teaching/`) — lists instructor courses + manager all
- `edit_course_description` (`/learning/course/<slug>/edit-description/`) — `CourseDescriptionForm`

**Authorization:**
```python
def can_manage_course(user, course):
    return course.instructor_id == user.id or can(user, "course.manage")
```

**Forms (`plugins/learning/forms/course.py`):**
- `CourseDescriptionForm` — `short_description` (3 rows) + `description` (RichText, 10 rows)

**Templates:**
- `learning/teaching.html` — dashboard with course cards
- `learning/course_description_form.html` — edit form with HTMX

**Auth Status API (`apps/pages/api.py`):**
```json
{
  "roles": ["teacher", "student", "editor", "moderator"],
  "can_manage_courses": true
}
```

**Role Logic:**
- `teacher` — `Course.objects.filter(instructor=user).exists()`
- `student` — `Enrollment.objects.filter(user=user).exists()`
- `editor` — `user_has_role(user, "Editor")` OR `can(user, "course.manage")`
- `moderator` — `user_has_role(user, "Moderator")` OR staff/superuser

---

### 7. Quiz-Moment Submit API & Lesson Player (PL-129, PL-136)

**Endpoint:** `POST /learning/lesson/<id>/quizzes/<id>/submit/`

**Features:**
- Login + verified enrollment required (403 otherwise)
- All question types: multiple_choice, true_false, multiple_select, short_answer
- `case_sensitive` honored for short_answer
- Creates/updates `QuizAttempt` + `QuizAnswer`
- Returns HTMX fragment (with `show_explanation`) or JSON
- Throttling: `max_attempts_per_day` → 429 + `Retry-After`

**Lesson View Context (`views/lessons.py`):**
- `video` — provider-aware (`resolve_video()` returns YouTube/Vimeo/HTML5)
- `quizzes` — with moment/trigger/auto_pause/allow_skip/show_marker
- `quiz_payload` — serialized for client

**Templates:**
- `learning/lesson.html` — video player, marker rail, quiz panels
- `learning/fragments/quiz_panel.html` — form fragment
- `learning/fragments/quiz_result.html` — result fragment

**Client (`assets/static/js/learning-video.js`):**
- Collapses pause-triggered panels (`.is-awaiting`)
- Opens on marker click or HTML5 `timeupdate`
- Pauses video on `auto_pause`
- Handles `require_correct_to_continue` / `allow_skip`

---

### 8. Frontend Operit Logo & Token Cleanup (PL-130, PL-137)

**Logo Assets:**
- `backend/assets/static/branding/operit/formints-logo-enhanced.svg` (source)
- `frontend/public/static/branding/operit/formints-logo-enhanced.svg` (copy)

**Components Updated:**
- `frontend/src/components/layout/Header.astro` — `<img src="/static/branding/operit/...">`
- `frontend/src/components/layout/Footer.astro` — same
- `frontend/src/components/ui/BrandMark.astro` — `currentColor` + `var(--color-op-*)` tokens
- `frontend/src/components/ui/ProductLogo.astro` — crest fallback → `operit` house brand

**Tokens (`frontend/src/styles/globals.css`):**
```css
--op-brand-operit: 238 55% 44%;      /* house brand */
--op-brand-signalroom: 204 66% 36%;  /* azure */
--op-brand-runbook: 258 44% 46%;     /* violet */
--op-brand-seatmap: 154 44% 32%;     /* fern */
--op-brand-debrief: 30 72% 40%;      /* amber */

.product-logo[data-brand="operit"] {
  color: hsl(var(--op-brand-operit));
  border-color: hsl(var(--op-brand-operit) / 0.35);
  background: hsl(var(--op-brand-operit) / 0.06);
}
```

**Legacy Removal:** `rg -n "#173B5C|#F26A21|structa\.cloud"` → zero matches in audited tree.

---

### 9. Automated Tests (PL-131)

| Module | Tests | Coverage |
|--------|-------|----------|
| `core.tests_plugins` | 7 | Plugin toggle, admin, CLI, fallback |
| `core.tests_theme` | 7 | Palette, logo finder, admin registrations |
| `apps.chat.tests` | 17 | Access, HTMX, attachments, notifications, polling |
| `plugins.learning.tests_controls` | 20 | Video/quiz, throttling, teacher, auth_status, seed |

**Total:** 97 tests (88 pre-existing + 9 new) — **All Pass**

---

### 10. Documentation (PL-133, PL-134)

**Created:**
- `docs/plans/controls-and-messaging.md` — Full operator/developer guide
- `docs/plans/specs/custom-platform-controls/followups.md` — All 7 follow-ups documented
- `docs/plans/specs/_learning-log.md` — Complete learning log
- Per-app/plugin READMEs with namespace/install guides
- Spec files (`plan.md`, `meta.json`, `followups.md`, etc.) — `lint_plan.py` → **PASS**

---

## Migration Summary

| Migration | App | Description |
|-----------|-----|-------------|
| `0001_initial` | `core` | `PluginState` model |
| `0001_initial` | `chat` | Conversation/Participant/Message |
| `0002_...` | `chat` | `notified` + `ChatAttachment` |
| `0007_...` | `learning` | Quiz/Attempt/Question/Choice/Answer |
| `0008_...` | `learning` | Lesson video + Quiz moment fields |
| `0009_...` | `learning` | `Quiz.max_attempts_per_day` |

**Verification:** `makemigrations --check --dry-run` → "No changes detected"

---

## Verification Summary

| Check | Result |
|-------|--------|
| `manage.py check` | ✅ (only pre-existing template-tag warning) |
| `makemigrations --check --dry-run` | ✅ "No changes detected" |
| `fragment_contract --check` | ✅ 19 fragments OK |
| `python manage.py test core apps.chat plugins.learning` | ✅ 97 tests OK |
| `tsc` on e2e specs | ✅ 0 errors |
| `astro check` | 22 pre-existing `@fusion/*` errors (unchanged) |
| `node --test tests/*.test.mjs` | 20 pass / 1 pre-existing fail |
| Spec lint (`lint_plan.py`) | **PASS** |

---

*Generated: 2026-12-19*  
*Commit: `ba7a949`*  
*Branch: `master`*