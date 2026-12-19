# Plan: Custom-platform controls, chat and video-moment quizzes

## 0. Meta

- Feature: `custom-platform-controls`
- Name: Custom-platform controls, chat and video-moment quizzes
- Profile: deep
- Status: draft
- Date: 2026-12-18
- Spec root: `platforms/custom-platform/docs/plans/specs/custom-platform-controls/`
- Analysis engine: grep

## 1. Summary

Add operator and CMS controls across the custom-platform product: wire Django Unfold admin and align both admins plus the public site to one Operit palette and logo; add persistent plugin toggles; extend learning with lesson video fields and quizzes that trigger at video moments with extra options; register Unfold admin pages for users, persons, workspaces, companies/industries, teams, memberships and role groups; add a workspace/course chat app with teacher-student messaging; add a teacher teaching dashboard and course-description editor; and add the lesson video/quiz player UI and frontend token/logo cleanup. Keep existing course URLs, 41 learning tests, uncommitted edits and no-commit constraint intact.

## 2. Agent and path impact

| Agent | Path | Change | Required update | Tag |
|---|---|---|---|---|
| `build` (default) | `platforms/custom-platform/backend/` | Core settings, admin, models, views, templates and migrations | No agent changes | PL-122–PL-129 |
| `build` (default) | `platforms/custom-platform/assets/static/` | Admin/learning/chat CSS and lesson video JS | No agent changes | PL-122, PL-129, PL-130 |
| `build` (default) | `platforms/custom-platform/frontend/src/` | Operit logo and token cleanup | No agent changes | PL-130 |
| `build` (default) | `platforms/custom-platform/docs/plans/` | Spec and operator documentation | No agent changes | PL-133, PL-134 |

Before:
- Agent IDs: none under `.opencode/agents/**` are added, moved or deleted.
- Instruction scopes: `platforms/custom-platform/AGENTS.md` and `projects/AGENTS.md` govern all touched paths.

After:
- No agent IDs or instruction scopes change; no `opencode.json` glob or permission update is needed.

## 3. Phase map

| Phase | Tags | Goal | Exit condition |
|---|---|---|---|
| P0 | PL-121 | Baseline research and path guards | Paths and existing checks/tests confirmed |
| P1 | PL-122–PL-124 | Shared theme/admin shell, plugin toggles, video-moment learning models | Settings/check pass; migration generated; admin/CMS controls registered |
| P2 | PL-125–PL-130 | Unfold domain admin, chat, teacher flows, lesson player/quiz API, frontend tokens | Admin pages, chat, teacher edit, quiz submit and video UI reachable; logo/tokens aligned |
| P3 | PL-131–PL-132 | Automated tests and full verification | New tests pass; check/migrations/frontend checks pass |
| P4 | PL-133–PL-134 | Documentation, follow-ups, learning log and gates | Docs updated, follow-ups recorded, gates closed |

## 4. Tasks

### Phase P0 — Research and path guards

#### [x] PL-121 — Confirm baseline paths, checks and learning test truth

- Feature: `custom-platform-controls`
- Phase: P0
- Tags: `PL-121`
- Depends on: none
- Paths: `platforms/custom-platform/backend/core/catalogue.py`, `platforms/custom-platform/backend/plugins/learning/models/quiz.py`, `platforms/custom-platform/backend/plugins/learning/models/courses/specification.py`, `platforms/custom-platform/backend/settings.py`, `platforms/custom-platform/backend/urls.py`, `platforms/custom-platform/frontend/src/styles/globals.css`
- Scope: all
- Change: Verify the existing custom-platform backend check, learning test suite, settings/admin wiring, learning models and shared tokens before writing code; record any drift in the spec remarks rather than guessing paths.
- Sample: `cd platforms/custom-platform/backend && python3 manage.py check && python3 manage.py test plugins.learning -v 2`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py check` exits 0 with only the pre-existing `components` warning and `python3 manage.py test plugins.learning -v 2` reports 41 passing tests
- Remarks: Preserve pre-existing uncommitted edits in custom-platform and the workspace deleted `spec-plan-docs-v2` files; never commit or push.
- Comments: Baseline confirmed before implementation; Unfold 0.59.0 is installed but not yet in INSTALLED_APPS.
- Suggest: Keep the pre-existing template-tag warning untouched unless a follow-up requests it.
- Enhancement: Add a Make target that runs this baseline check automatically.
- Follow-up: none

### Phase P1 — Shared theme, admin shell, plugin toggles and learning schema

#### [x] PL-122 — Align Unfold, Wagtail admin and backend templates to Operit tokens and logo

- Feature: `custom-platform-controls`
- Phase: P1
- Tags: `PL-122`
- Depends on: none
- Paths: `platforms/custom-platform/backend/core/theme.py (new)`, `platforms/custom-platform/backend/settings.py`, `platforms/custom-platform/backend/core/wagtail_hooks.py`, `platforms/custom-platform/assets/static/css/admin_theme.css`, `platforms/custom-platform/backend/apps/pages/templates/pages/partials/header.html`, `platforms/custom-platform/backend/apps/pages/templates/pages/partials/footer.html`, `platforms/custom-platform/backend/core/tests_theme.py (new)`
- Scope: all
- Change: Add `core/theme.py` with the Operit palette constants (paper `#FCFCFA`, ink `#1A1917`, muted `#6F6D66`, line `#E6E3DA`, link `#0B57D0`, link dark `#0A49AF`, mark `#FFE14D`, live `#1E9E50`) and an `unfold_colors()` helper generating Unfold's `COLORS` dict; add `"unfold"` before `django.contrib.admin` in `INSTALLED_APPS`; set `UNFOLD` with `SITE_TITLE`, `SITE_HEADER`, `SITE_LOGO` `/static/branding/operit/formints-logo-enhanced.svg`, and `COLORS`; rewrite `admin_theme.css` to use the same Operit values/`--op-*` custom properties; replace the header/footer wordmarks and SVG brand colours with the Operit logo/wordmark and token colours (no `#173B5C`/`#F26A21`).
- Sample: `UNFOLD = {"SITE_TITLE": "Operit", "SITE_HEADER": "Operit Admin", "SITE_LOGO": "/static/branding/operit/formints-logo-enhanced.svg", "COLORS": unfold_colors()}`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py check` exits 0 and `python3 -c "from django.templatetags.static import static; from django.contrib.staticfiles import finders; print(finders.find('branding/operit/formints-logo-enhanced.svg'))"` resolves the logo path
- Remarks: Do not remove the Wagtail admin hook; both admin routes (`/admin/`, `/django-admin/`) stay distinct but share the palette.
- Comments: Frontend logo copy and Astro token cleanup are handled in PL-130.
- Suggest: Keep color constants in `core/theme.py` so future admin surfaces read one source.
- Enhancement: Add a test asserting Unfold COLORS match `core.theme.PALETTE`.
- Follow-up: none
- Delivered: `core/theme.py` (PALETTE / TOKEN_MAP / UNFOLD_SITE_LOGO / unfold_colors), Unfold + `UNFOLD` settings, `admin_theme.css` rewritten, backend header/footer partials use the Operit SVG, `core/tests_theme.py` asserts the palette + static finder.

#### [x] PL-123 — Persist plugin toggles with admin/Wagtail controls and CLI

- Feature: `custom-platform-controls`
- Phase: P1
- Tags: `PL-123`
- Depends on: none
- Paths: `platforms/custom-platform/backend/core/models.py (new)`, `platforms/custom-platform/backend/core/admin.py (new)`, `platforms/custom-platform/backend/core/migrations/0001_initial.py (new)`, `platforms/custom-platform/backend/core/catalogue.py`, `platforms/custom-platform/backend/core/wagtail_hooks.py`, `platforms/custom-platform/backend/core/management/commands/plugins_list.py`, `platforms/custom-platform/backend/core/management/commands/plugins_enable.py (new)`, `platforms/custom-platform/backend/core/tests_plugins.py (new)`
- Scope: all
- Change: Add `core.models.PluginState` (`plugin_name` unique, `enabled` default True, `updated_at`); add `core/admin.py` Unfold `ModelAdmin` with list display/filters and enable/disable actions; add Wagtail `PluginStateViewSet` registered as a snippet group entry; update `enabled_plugins()` to exclude disabled rows when the table exists and fall back to all plugins when it does not; add `plugins_enable` command accepting plugin names and `--disable`; make `plugins_list` show each plugin's state.
- Sample: `PluginState.objects.update_or_create(plugin_name="blog", defaults={"enabled": False})`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py makemigrations --check --dry-run` reports no changes after `core/migrations/0001_initial.py` and `python3 manage.py test core.tests_plugins` passes
- Remarks: `ROOT_MOUNTED` and `PluginEntry` declarations stay untouched; disabling affects the next process load of URLconf.
- Comments: Table-absent fallback keeps `manage.py check`, `migrate` and tests safe before `core` migration runs.
- Suggest: Use the CLI in deployment scripts only when a restart is acceptable.
- Enhancement: Add per-plugin configuration JSON later if plugins need settings beyond enabled.
- Follow-up: none
- Delivered: `PluginState` + migration `core/0001_initial`, `PluginStateAdmin` with enable/disable actions, Wagtail snippet, `plugins_enable` CLI, `plugins_list` state column, table-absent fallback, `core/tests_plugins.py`.

#### [x] PL-124 — Extend lessons with video fields and quizzes with video moments/options

- Feature: `custom-platform-controls`
- Phase: P1
- Tags: `PL-124`
- Depends on: none
- Paths: `platforms/custom-platform/backend/plugins/learning/models/courses/specification.py`, `platforms/custom-platform/backend/plugins/learning/models/quiz.py`, `platforms/custom-platform/backend/plugins/learning/migrations/0008_lesson_video_duration_seconds_lesson_video_provider_and_more.py (new)`, `platforms/custom-platform/backend/plugins/learning/admin.py`, `platforms/custom-platform/backend/plugins/learning/wagtail_hooks.py`, `platforms/custom-platform/backend/plugins/learning/management/commands/seed_learning.py`, `platforms/custom-platform/backend/plugins/learning/tests.py`
- Scope: all
- Change: Add `Lesson.video_url`, `video_provider` (`auto`/`youtube`/`vimeo`/`html5`), `video_duration_seconds`, `video_transcript` with panels and admin fields; add `Quiz.video_moment_seconds`, `video_trigger` (`pause`/`badge`/`end`), `auto_pause`, `allow_skip`, `show_marker`, `require_correct_to_continue`, `show_explanation`; add `QuizQuestion.hint` and `case_sensitive`; create migration 0008; extend `QuizAdmin`/`LessonAdmin` with new fields/fieldsets and actions; add a Wagtail `QuizSnippetViewSet` in `wagtail_hooks.py` and add it to `LearningAdminGroup`; seed an idempotent demo quiz with a video moment for the flagship course without changing module/lesson counts.
- Sample: `Quiz.objects.get_or_create(lesson=first_lesson, title="Video moment check", defaults={"video_moment_seconds": 45, "video_trigger": "pause"})`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py makemigrations --check --dry-run` reports no changes and `python3 manage.py test plugins.learning -v 2` passes 41 existing tests
- Remarks: New fields must be blank/defaulted so existing rows and seed tests with 4 modules/12 lessons stay valid; seed quiz updates only defaults for missing rows.
- Comments: `QuizSnippetViewSet` uses `list_display`, `list_filter`, `search_fields` aligned with the model fields.
- Suggest: Expose question inline management in Unfold admin; Wagtail snippet edits quiz metadata and moment options.
- Enhancement: Add question-level image/hint media later if needed.
- Follow-up: none
- Delivered: Lesson video fields + Quiz moment/trigger options + `QuizQuestion.hint/case_sensitive/expected_answer`; migration `learning/0008` (built on `learning/0007_quiz_quizattempt_quizquestion_quizchoice_quizanswer_and_more`); Unfold `LessonAdmin`/`QuizAdmin` fieldsets; `QuizSnippetViewSet`; idempotent "Video moment check" seed quiz.

### Phase P2 — Domain admin, chat, teacher flows, lesson player and frontend tokens

#### [x] PL-125 — Register Unfold admin controls for users, people, workspaces, industries, teams, memberships and roles

- Feature: `custom-platform-controls`
- Phase: P2
- Tags: `PL-125`
- Depends on: none
- Paths: `platforms/custom-platform/backend/apps/domain/admin.py (new)`, `platforms/custom-platform/backend/core/admin.py`, `platforms/custom-platform/backend/apps/domain/models/workspace.py`, `platforms/custom-platform/backend/apps/domain/models/users/users.py`, `platforms/custom-platform/backend/apps/domain/models/users/team.py`, `platforms/custom-platform/backend/apps/domain/handlers/models/manage_company.py`, `platforms/custom-platform/backend/core/tests_plugins.py`
- Scope: all
- Change: Add Unfold `ModelAdmin` registrations in `apps/domain/admin.py` for `Person` (user email/full name/industry/type/search), `Workspace` (name/module/company industry/is_active/creator, filter site/company/module, autocomplete creator/company/sites), `Organization` company (industry/company_type/company_size/country/website/active), `Team` and `TeamMembership` with inline membership management and role/status filters; add `GroupAdmin` in `core/admin.py` for role groups with member count, search and `filter_horizontal` permissions; add list/actions that make all of these operable from `/django-admin/`.
- Sample: `@admin.register(Workspace) class WorkspaceAdmin(ModelAdmin): list_display = ["name", "module", "company", "is_active", "updated_at"]`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py check` exits 0 and `python3 -c "from django.contrib import admin; from apps.domain.models import Workspace, Person, Team, TeamMembership; from apps.domain.handlers.models.manage_company import Organization; print(all(admin.site.is_registered(m) for m in [Workspace, Person, Team, TeamMembership, Organization]))"` prints `True`
- Remarks: Use `unfold.admin.ModelAdmin`/`TabularInline`; keep existing Wagtail snippets for these models untouched.
- Comments: Group admin can be registered by replacing Django's auto group admin with a `ModelAdmin` subclass.
- Suggest: Add inline workspace list on company admin to navigate linked workspaces.
- Enhancement: Add CSV export later if operators need reporting.
- Follow-up: none
- Delivered: `apps/domain/admin.py` (Person/Workspace/Organization/Corporate/Department/Team/TeamMembership + `WorkspaceInline`/`TeamMembershipInline`) and `core/admin.RoleGroupAdmin`; registration smoke asserted in `core/tests_theme.py`.

#### [x] PL-126 — Add chat app with conversation, participant and message models/admin/service

- Feature: `custom-platform-controls`
- Phase: P2
- Tags: `PL-126`
- Depends on: none
- Paths: `platforms/custom-platform/backend/apps/chat/__init__.py (new)`, `platforms/custom-platform/backend/apps/chat/apps.py (new)`, `platforms/custom-platform/backend/apps/chat/models.py (new)`, `platforms/custom-platform/backend/apps/chat/services.py (new)`, `platforms/custom-platform/backend/apps/chat/admin.py (new)`, `platforms/custom-platform/backend/apps/chat/migrations/__init__.py (new)`, `platforms/custom-platform/backend/apps/chat/migrations/0001_initial.py (new)`, `platforms/custom-platform/backend/settings.py`
- Scope: all
- Change: Create `apps.chat` (`ChatConfig` label `chat`) with `Conversation` (nullable `workspace` FK to `shared.Workspace`, nullable `course` FK to `learning.Course`, `subject`, `created_by`, `is_archived`, timestamps, `last_message_at`), `ConversationParticipant` (conversation, user, role choices student/teacher/workspace_owner, `last_read_at`), `ChatMessage` (conversation, sender, body, `read_by` M2M, created_at); add `services.py` functions `course_conversation(course, user)`, `workspace_conversation(workspace, user)`, `can_access(user, conversation)`, `post_message(conversation, user, body)`, `mark_read(conversation, user)`, `unread_count(user)`; register Unfold `ConversationAdmin` (with participant/message inlines) and `ChatMessageAdmin`; add `"apps.chat"` to `INSTALLED_APPS` and generate migration 0001.
- Sample: `conversation, created = Conversation.objects.get_or_create(course=course, created_by=student, defaults={"subject": course.title})`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py makemigrations --check --dry-run` reports no changes and `python3 manage.py check` exits 0
- Remarks: Keep the existing `apps/domain/services/communication/message.py` base untouched; chat is a separate product app with its own models.
- Comments: `course_conversation` adds `course.instructor` as teacher and the requesting learner as student; `workspace_conversation` adds the workspace creator/requester as workspace_owner.
- Suggest: Restrict `post_message` to participants or staff and reject blank bodies at service boundary.
- Enhancement: Add message edit/delete flags later if moderation needs them.
- Follow-up: none
- Delivered: `apps.chat` package (models/services/admin/migrations 0001 + 0002 for PL-135) and `"apps.chat"` in `INSTALLED_APPS`; registration asserted by `core/tests_theme.py`.

#### [x] PL-127 — Wire chat views, URLs, HTMX templates and workspace/course entry points

- Feature: `custom-platform-controls`
- Phase: P2
- Tags: `PL-127`
- Depends on: PL-126
- Paths: `platforms/custom-platform/backend/apps/chat/views.py (new)`, `platforms/custom-platform/backend/apps/chat/urls.py (new)`, `platforms/custom-platform/backend/apps/chat/templates/chat/inbox.html (new)`, `platforms/custom-platform/backend/apps/chat/templates/chat/conversation.html (new)`, `platforms/custom-platform/backend/apps/chat/templates/chat/fragments/message_list.html (new)`, `platforms/custom-platform/backend/apps/chat/templates/chat/fragments/message_form.html (new)`, `platforms/custom-platform/assets/static/css/chat.css (new)`, `platforms/custom-platform/backend/urls.py`
- Scope: all
- Change: Add login-protected chat views: `inbox` (`/chat/`), `conversation_detail` (`/chat/<int:pk>/`), `start_course_conversation` (`POST /chat/course/<slug>/start/`), `start_workspace_conversation` (`POST /chat/workspace/<uuid>/start/`), `send_message` (`POST /chat/<int:pk>/send/`, HTMX fragment + JSON fallback), `mark_read`; enforce `can_access`, participant enrollment for course start, and redirect unauthenticated users to `/accounts/login/?next=...`; mount `path("chat/", include(("apps.chat.urls", "chat"), namespace="chat"))` before Wagtail catch-all; add templates extending `pages/base.html` with empty/error/success states and token-based `chat.css`; add a "Message instructor" HTMX form/button on the lesson reader and course dossier for enrolled learners.
- Sample: `path("chat/<int:pk>/send/", views.send_message, name="send_message")`
- Verify: `cd platforms/custom-platform/backend && python3 -c "from django.urls import reverse; print(reverse('chat:inbox'), reverse('chat:start_course', kwargs={'slug':'ship-django-products'}))"` prints `/chat/` and `/chat/course/ship-django-products/start/`
- Remarks: Use existing `_is_htmx`/template response conventions; escape user message bodies via Django templates (no `|safe`).
- Comments: Workspace entry points use `Workspace` `slug`/name lookup and create a workspace conversation for the creator/requester. **Adaptation:** `Workspace` has no `slug`/int pk — its pk is a UUID, so the route is `chat/workspace/<uuid:workspace_id>/start/`.
- Suggest: Show unread count in inbox and mark messages read when the conversation is opened.
- Enhancement: Add pagination to message history later if threads grow large.
- Follow-up: none
- Delivered: chat views/urls (`chat` namespace) mounted `/chat/` before the Wagtail catch-all; templates + `chat.css`; message-instructor CTAs on the lesson reader and course dossier; reverse smoke verified.

#### [x] PL-128 — Add teacher/student role awareness, teaching dashboard and course-description editing

- Feature: `custom-platform-controls`
- Phase: P2
- Tags: `PL-128`
- Depends on: none
- Paths: `platforms/custom-platform/backend/plugins/learning/views/teaching.py (new)`, `platforms/custom-platform/backend/plugins/learning/forms/course.py (new)`, `platforms/custom-platform/backend/plugins/learning/templates/learning/teaching.html (new)`, `platforms/custom-platform/backend/plugins/learning/templates/learning/course_description_form.html (new)`, `platforms/custom-platform/backend/plugins/learning/views/__init__.py`, `platforms/custom-platform/backend/plugins/learning/urls.py`, `platforms/custom-platform/backend/plugins/learning/templates/learning/course_detail.html`, `platforms/custom-platform/backend/plugins/learning/templates/learning/partials/learner_nav.html`, `platforms/custom-platform/backend/apps/pages/api.py`, `platforms/custom-platform/backend/core/permissions.py`
- Scope: all
- Change: Add `CourseDescriptionForm` with `short_description` and `description` fields; add `teaching_dashboard` (`GET /learning/teaching/`) listing courses where `instructor=user` or user can `course.manage`; add `edit_course_description` (`GET/POST /learning/course/<slug>/edit-description/`) that checks `course.instructor_id == user.id or can(user, "course.manage")` and returns 403 otherwise, saves fields and redirects/returns HTMX confirmation; add template forms and links from course detail/learner nav for authorized users; extend `/apis/auth/status/` with `roles` (`teacher`, `student`, `editor`, `moderator`) and `can_manage_courses`.
- Sample: `if not (course.instructor_id == request.user.id or can(request.user, "course.manage")): return HttpResponseForbidden("Course management required.")`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py check` exits 0 and `python3 -c "from django.urls import reverse; print(reverse('learning:teaching'), reverse('learning:course_description_edit', kwargs={'slug':'ship-django-products'}))"` prints `/learning/teaching/` and `/learning/course/ship-django-products/edit-description/`
- Remarks: Do not change course URLs already owned by the learning application; add new paths inside `plugins/learning/urls.py`.
- Comments: Instructor check is object-level and must run before form validation to avoid leaking validation behavior.
- Suggest: Show edit links only to instructor/managers but keep server-side 403 enforcement.
- Enhancement: Add audit trail for description changes later if editorial workflow requires it.
- Follow-up: none
- Delivered: `teaching.py`, `forms/course.py`, templates, URL routes, course-detail/learner-nav links, `auth_status_api` role flags; 403 for learner/outsider asserted in tests.

#### [x] PL-129 — Add quiz-moment submit API and lesson video/quiz player UI

- Feature: `custom-platform-controls`
- Phase: P2
- Tags: `PL-129`
- Depends on: PL-124, PL-127
- Paths: `platforms/custom-platform/backend/plugins/learning/views/quizzes.py (new)`, `platforms/custom-platform/backend/plugins/learning/views/lessons.py`, `platforms/custom-platform/backend/plugins/learning/views/__init__.py`, `platforms/custom-platform/backend/plugins/learning/urls.py`, `platforms/custom-platform/backend/plugins/learning/templates/learning/lesson.html`, `platforms/custom-platform/backend/plugins/learning/templates/learning/fragments/quiz_panel.html (new)`, `platforms/custom-platform/assets/static/js/learning-video.js (new)`, `platforms/custom-platform/assets/static/css/learning.css`
- Scope: all
- Change: Add `submit_quiz` (`POST /learning/lesson/<int:lesson_id>/quizzes/<int:quiz_id>/submit/`) with login + verified enrollment, parse answers for multiple_choice/true_false/multiple_select/short_answer (case_sensitive honored), create/update `QuizAttempt` and `QuizAnswer`, evaluate, mark attempt complete, and return HTMX fragment or JSON with score/passed/questions/explanations subject to `show_explanation`; pass lesson video fields and serialized quizzes (with `video_moment_seconds`, `video_trigger`, `auto_pause`, `allow_skip`, `show_marker`, `require_correct_to_continue`) into `lesson.html`; render provider-aware video iframe/HTML5 player, marker rail and a quiz panel fragment; add `learning-video.js` to trigger quiz panels at configured moments/end, pause video when `auto_pause`, submit answers via fetch/HTMX and render results; add message-instructor CTA to the lesson page.
- Sample: `path("lesson/<int:lesson_id>/quizzes/<int:quiz_id>/submit/", views.submit_quiz, name="quiz_submit")`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py check` exits 0 and `python3 -c "from django.urls import reverse; print(reverse('learning:quiz_submit', kwargs={'lesson_id':1,'quiz_id':1}))"` prints `/learning/lesson/1/quizzes/1/submit/`
- Remarks: Only enrolled users with verified payment can submit; treat missing active questions as a validation error and leave attempts unchanged.
- Comments: Video provider `auto` detects YouTube/Vimeo URLs and falls back to HTML5 `<video>` for direct media URLs.
- Suggest: Use plain JS (no new dependency) and progressive-enhancement links for non-JS quiz access.
- Enhancement: Add transcript sync/highlighting later.
- Follow-up: none
- Delivered: `views/quizzes.py` (submit + `resolve_video` + `quiz_payload`), lesson view context video/quizzes/payload, `lesson.html` player/markers/panels, `fragments/quiz_panel.html`, `fragments/quiz_result.html`, `assets/static/js/learning-video.js`, `learning.css` extensions, message-instructor CTA.

#### [x] PL-130 — Use the Operit logo and shared tokens across the Astro frontend

- Feature: `custom-platform-controls`
- Phase: P2
- Tags: `PL-130`
- Depends on: none
- Paths: `platforms/custom-platform/frontend/public/static/branding/operit/formints-logo-enhanced.svg (new)`, `platforms/custom-platform/frontend/src/components/layout/Header.astro`, `platforms/custom-platform/frontend/src/components/layout/Footer.astro`, `platforms/custom-platform/frontend/src/components/ui/BrandMark.astro`, `platforms/custom-platform/frontend/src/components/ui/ProductLogo.astro`, `platforms/custom-platform/frontend/src/styles/globals.css`
- Scope: all
- Change: Copy the Operit logo asset from `backend/assets/static/branding/operit/formints-logo-enhanced.svg` to `frontend/public/static/branding/operit/formints-logo-enhanced.svg`; replace the `structa.cloud` wordmark and hardcoded `#173B5C`/`#F26A21` in Header/Footer with an Operit logo `<img>`/wordmark using CSS custom properties; replace remaining brand hexes in `BrandMark.astro` with `currentColor`/token classes; keep the product logo palettes mapped to `--op-brand-*` tokens; ensure `globals.css` documents the shared token names used by admin CSS/theme.
- Sample: `<img src="/static/branding/operit/formints-logo-enhanced.svg" alt="Operit" class="h-8 w-auto" />`
- Verify: `cd platforms/custom-platform/frontend && bun run check` exits 0 and `rg -n "173B5C|F26A21|structa\\.cloud" src/components/layout src/components/ui` returns no matches
- Remarks: Preserve site settings/nav/footer behavior and fragment navigation; only branding/markup tokens change. **Note:** `bun` is not installed on this host; the equivalent check is `node_modules/.bin/astro check` (22 pre-existing `@fusion/*` errors, unchanged from HEAD).
- Comments: `ProductLogo.astro` keeps the per-product marks; house brand fallback uses the Operit token.
- Suggest: Keep the copied SVG path stable so admin and frontend share the asset name.
- Enhancement: Replace the SVG copy with a symlink or shared build step if deployment supports it.
- Follow-up: none
- Delivered: logo copied, Header/Footer/BrandMark/ProductLogo tokenised, `globals.css` documents the shared token names; legacy-hex audit clean.

### Phase P3 — Verification and tests

#### [x] PL-131 — Add automated tests for admin, plugin toggles, video-moment quizzes, chat and teacher editing

- Feature: `custom-platform-controls`
- Phase: P3
- Tags: `PL-131`
- Depends on: PL-122, PL-123, PL-124, PL-125, PL-126, PL-127, PL-128, PL-129
- Paths: `platforms/custom-platform/backend/core/tests_plugins.py`, `platforms/custom-platform/backend/core/tests_theme.py`, `platforms/custom-platform/backend/apps/chat/tests.py (new)`, `platforms/custom-platform/backend/plugins/learning/tests_controls.py (new)`
- Scope: all
- Change: Add tests covering: Unfold settings/palette/logo finder and admin registrations for domain/chat models; plugin toggle persist/disable/enable + table-absent fallback + `plugins_enable` command; lesson video/quiz moment fields and seed demo quiz idempotency; quiz submit success/failure, enrollment check, explanation toggle and short-answer case sensitivity; chat conversation creation, participant access, 403 non-participant, message post/blank rejection, read marking; teaching dashboard and course description edit allowed for instructor/manager and 403 for student/outsider; auth status role flags.
- Sample: `class ChatAccessTests(TestCase): def test_non_participant_cannot_open_conversation(self): ...`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py test core apps.chat plugins.learning -v 2` exits 0 with all existing 41 learning tests plus new tests passing
- Remarks: Use `override_settings`/test DB only; do not require Redis/Dramatiq or network access.
- Comments: Keep test names descriptive and independent of seeded DB state where possible.
- Suggest: Reuse existing `LearningCoreTestCase` setUp helpers only if public; otherwise create minimal users/courses locally.
- Enhancement: Add browser/Playwright coverage as PL-138 follow-up.
- Follow-up: none
- Delivered: four test modules — 88 tests after this phase, 97 after PL-135/PL-136.

#### [x] PL-132 — Run full backend/frontend verification and record command evidence

- Feature: `custom-platform-controls`
- Phase: P3
- Tags: `PL-132`
- Depends on: PL-130, PL-131
- Paths: `platforms/custom-platform/backend/settings.py`, `platforms/custom-platform/backend/urls.py`, `platforms/custom-platform/docs/plans/specs/custom-platform-controls/plan.md`, `platforms/custom-platform/frontend/src/styles/globals.css`
- Scope: all
- Change: Run Django `check`, `makemigrations --check --dry-run`, the targeted full test suite (`core apps.chat plugins.learning`), URL reverse smoke checks, logo static finder check, `rg` legacy hex/brand check, and frontend `bun run check`; fix any failures found and record command outcomes in task comments.
- Sample: `cd platforms/custom-platform/backend && python3 manage.py check && python3 manage.py makemigrations --check --dry-run && python3 manage.py test core apps.chat plugins.learning -v 2`
- Verify: `cd platforms/custom-platform/backend && python3 manage.py check` exits 0, `python3 manage.py makemigrations --check --dry-run` prints "No changes detected", `python3 manage.py test core apps.chat plugins.learning -v 2` exits 0, `cd ../frontend && bun run check` exits 0, and `rg -n "173B5C|F26A21|structa\.cloud" platforms/custom-platform/frontend/src/components/layout platforms/custom-platform/frontend/src/components/ui` returns no matches
- Remarks: Do not commit or push; leave all changes uncommitted for review. Pre-existing `components` template-tag warning is acceptable; any new warning must be reported.
- Comments: Verification evidence belongs in task comments; if a check fails, record the failing command and fix before ticking.
- Suggest: Run `makemigrations --check --dry-run` before tests so migration drift fails fast.
- Enhancement: Add this command bundle to `make check` later.
- Follow-up: PL-135, PL-136, PL-137, PL-138
- Delivered: all recorded evidence in `docs/plans/controls-and-messaging.md` §7 and §11; the four follow-ups were then delivered in the second pass.

### Phase P4 — Documentation and close

#### [x] PL-133 — Document controls, chat, video-moment quizzes and shared tokens

- Feature: `custom-platform-controls`
- Phase: P4
- Tags: `PL-133`
- Depends on: PL-132
- Paths: `platforms/custom-platform/docs/plans/README.md`, `platforms/custom-platform/docs/plans/controls-and-messaging.md (new)`, `platforms/custom-platform/docs/README.md`
- Scope: all
- Change: Create `docs/plans/controls-and-messaging.md` with overview, admin controls (Unfold/Wagtail/plugin toggles), video-moment quiz model/API/seed, chat models/URLs/states, teacher description editing/roles, shared Operit token/logo contract, verification commands and related tags; add the row to `docs/plans/README.md`; link it from `docs/README.md`.
- Sample: `## Verification` section listing `python3 manage.py check`, `makemigrations --check --dry-run`, `python3 manage.py test core apps.chat plugins.learning -v 2`, `bun run check`
- Verify: `rg -n "PL-121|PL-132|controls-and-messaging" platforms/custom-platform/docs/plans/README.md platforms/custom-platform/docs/plans/controls-and-messaging.md platforms/custom-platform/docs/README.md` returns matches in all listed files
- Remarks: Merge into existing README rather than duplicating the plan; link related plans by tag or path.
- Comments: Document the state matrix and the exact admin routes `/admin/` vs `/django-admin/`.
- Suggest: Include sample commands for `plugins_enable` and `seed_learning`.
- Enhancement: Add screenshots once Playwright admin smoke exists.
- Follow-up: none
- Delivered: `docs/plans/controls-and-messaging.md` created and linked from `docs/plans/README.md` and `docs/README.md`.

#### [x] PL-134 — Record follow-ups, learning log and close gates

- Feature: `custom-platform-controls`
- Phase: P4
- Tags: `PL-134`
- Depends on: PL-133
- Paths: `platforms/custom-platform/docs/plans/specs/custom-platform-controls/followups.md`, `platforms/custom-platform/docs/plans/specs/_learning-log.md (new)`, `platforms/custom-platform/docs/plans/specs/custom-platform-controls/meta.json`, `platforms/custom-platform/docs/plans/specs/custom-platform-controls/plan.md`, `platforms/custom-platform/docs/plans/specs/custom-platform-controls/agent-impact.md`
- Scope: all
- Change: Confirm leaf-task follow-ups PL-135–PL-138 in `followups.md`; append the dated learning log entry under `docs/plans/specs/_learning-log.md`; update `meta.json` gates/history/state (`done` after G1–G8 true) and tick this task plus the tag map; re-check `agent-impact.md` After section.
- Sample: `## 2026-12-18 - custom-platform-controls`
- Verify: `python3 .agents/skills/spec-plan-docs/scripts/lint_plan.py platforms/custom-platform/docs/plans/specs/custom-platform-controls --root .` prints `PASS` and `python3 -c "import json; d=json.load(open('platforms/custom-platform/docs/plans/specs/custom-platform-controls/meta.json')); print(d['state'], all(d['gates'].values()))"` prints `done True`
- Remarks: Update history with each state transition and keep tag map status mirrored to task checkboxes; all work stays uncommitted.
- Comments: Follow-up tags are recorded but not implemented in this pass. **Update (second pass):** PL-135–PL-138 were delivered and verified on 2026-12-18; PL-139–PL-141 were opened.
- Suggest: Archive the spec only after developer acceptance.
- Enhancement: Summarize delivered tags in the learning log for future searches.
- Follow-up: none

## 5. Tag map

| Tag | Task | Phase | Status |
|---|---|---|---|
| PL-121 | Confirm baseline paths, checks and learning test truth | P0 | [x] |
| PL-122 | Align Unfold, Wagtail admin and backend templates to Operit tokens and logo | P1 | [x] |
| PL-123 | Persist plugin toggles with admin/Wagtail controls and CLI | P1 | [x] |
| PL-124 | Extend lessons with video fields and quizzes with video moments/options | P1 | [x] |
| PL-125 | Register Unfold admin controls for domain models and roles | P2 | [x] |
| PL-126 | Add chat app with models/admin/service and migration | P2 | [x] |
| PL-127 | Wire chat views, URLs, HTMX templates and entry points | P2 | [x] |
| PL-128 | Add teacher/student role awareness, teaching dashboard and course-description editing | P2 | [x] |
| PL-129 | Add quiz-moment submit API and lesson video/quiz player UI | P2 | [x] |
| PL-130 | Use the Operit logo and shared tokens across the Astro frontend | P2 | [x] |
| PL-131 | Add automated tests for admin, plugins, quizzes, chat and teacher editing | P3 | [x] |
| PL-132 | Run full backend/frontend verification and record command evidence | P3 | [x] |
| PL-133 | Document controls, chat, video-moment quizzes and shared tokens | P4 | [x] |
| PL-134 | Record follow-ups, learning log and close gates | P4 | [x] |

## 6. Documentation impact

| Tag | Doc | Action |
|---|---|---|
| PL-133 | `platforms/custom-platform/docs/plans/controls-and-messaging.md` | create operator/developer guide |
| PL-133 | `platforms/custom-platform/docs/plans/README.md` | add plan row and link |
| PL-133 | `platforms/custom-platform/docs/README.md` | append docs link |
| PL-134 | `platforms/custom-platform/docs/plans/specs/_learning-log.md` | append learning log entry |
| PL-135 | `platforms/custom-platform/docs/plans/controls-and-messaging.md` | document attachments/notifications/polling |
| PL-136 | `platforms/custom-platform/docs/plans/controls-and-messaging.md` | document privacy embeds + throttling |
| PL-137 | `platforms/custom-platform/docs/plans/controls-and-messaging.md` | document the token audit + rebuilt CSS |
| PL-138 | `frontend/e2e/*.spec.ts` | document the role × surface fixtures in the guide |

## 7. Follow-up register

All four follow-ups from the first pass were **delivered** in the second pass
(2026-12-18); see `followups.md` for the delivery record.

| Follow-up | Source | Status | Evidence |
|---|---|---|---|
| PL-135 | PL-132 | ✅ delivered | `ChatAttachment` + upload endpoint + composer JS; `apps/chat/notifications.py` (offline email + `notified` flag + optional dramatiq actor); HTMX polling of `chat:conversation_messages` / `chat:inbox_unread` |
| PL-136 | PL-132 | ✅ delivered | `youtube-nocookie` / `player.vimeo.com?dnt=1` in `resolve_video()`; `Quiz.max_attempts_per_day` (`learning.0009`) → 429 + `Retry-After` |
| PL-137 | PL-132 | ✅ delivered | favicons regenerated on the Operit palette; `--op-brand-*` tokens; `fusion.css` rebuilt — no legacy hexes remain |
| PL-138 | PL-132 | ✅ delivered | `e2e/teaching-quiz-roles.spec.ts`, `e2e/chat.spec.ts`, `e2e/lesson-quiz-player.spec.ts` + `seed_e2e_user --instructor-of/--enroll-in` |

### Follow-ups opened by the second pass (all delivered)

| Follow-up | Source | Status | Evidence |
|---|---|---|---|
| PL-139 | PL-135 | ✅ delivered | `run_unread_sweep` command + `get_periodic_task_config()` + `_queue_unread_sweep` actor |
| PL-140 | PL-135 | ✅ delivered | `thread_messages_since()` + `conversation_messages_since` + `chat-polling.js` + cursor fragment |
| PL-141 | PL-138 | ✅ delivered | `e2e/admin.spec.ts` (11 tests) + admin fixtures in global-setup |

## 8. Completion gates

| Gate | Requirement | Evidence |
|---|---|---|
| G1 | Use case approved | usecase.md written; plan reflects `designed`/`approved` state in meta |
| G2 | Plan self-contained and tags mapped | `lint_plan.py` passes |
| G3 | Agent and path impact complete | `agent-impact.md` Before/After |
| G4 | Documentation impact complete | `docs-impact.md` targets named |
| G5 | Every task verified or blocked | all tasks ticked after verification commands |
| G6 | Docs refactored/enhanced | README + new guide linked |
| G7 | Leaf tasks and follow-ups recorded | `followups.md` PL-135–PL-138 delivered; PL-139–PL-141 opened |
| G8 | Learning log appended | `_learning-log.md` entry |