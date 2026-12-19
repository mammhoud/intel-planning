# Use Case — Custom-platform controls, chat and video-moment quizzes

## Problem
Operators, instructors and learners of the custom-platform product needed controls that the Wagtail-only admin could not offer:

1. **No plugin controls.** Plugin mounting was code-only; operators could not enable/disable a plugin without a deploy.
2. **No operator admin for domain data.** Users, persons, workspaces, companies/industries, teams and memberships had no staff surface (Wagtail snippets are editorial, not operator, tools).
3. **Learning videos were decorative.** Lessons had no video metadata, and quizzes could only sit at the end of a lesson — no moment-triggered checks, no options for pausing, markers, skipping or explanations.
4. **No teacher↔student messaging.** Course conversations happened over email; workspace owners had no thread surface.
5. **Teachers could not edit their own course copy** without a full editor role in Wagtail.
6. **Brand drift.** The Django/Wagtail admin, the public site and the favicons used a legacy `structa.cloud` palette (`#173B5C`/`#F26A21`) with no shared token contract.

## Actors
- **Operator** — manages plugin state, users, workspaces, companies, industries, teams and role groups from `/django-admin/` (Unfold).
- **Instructor (teacher)** — owns courses; edits their course descriptions; answers learner messages.
- **Learner (student)** — enrolls, watches lessons, answers video-moment quizzes, messages the instructor.
- **Workspace owner** — converses with workspace members.
- **Editor / Moderator** — editorial roles that may manage every course (`course.manage`).

## Scenarios (happy paths)
1. Operator disables the blog plugin with `manage.py plugins_enable blog --disable`; the next process load mounts the remaining catalogue.
2. Operator filters workspaces by module and company, and edits a `Team` with its membership inline from `/django-admin/`.
3. A learner watches a lesson; at 45 s the video pauses and a quiz panel opens; answering submits via HTMX and shows the score + explanation.
4. The learner opens the course dossier and presses **MESSAGE INSTRUCTOR**; a conversation with the instructor is created and the message arrives in both inboxes.
5. The instructor opens `/learning/teaching/`, edits the course description, and the public dossier shows the new copy immediately.
6. A participant drags a PDF into the chat composer; the file uploads, then the message carries it.
7. Every surface (Unfold admin, Wagtail admin, Astro site, favicon) renders the same Operit palette and logo.

## Acceptance criteria (EARS-style)
- **When** a `PluginState` row exists with `enabled=False`, `core.catalogue.enabled_plugins()` **shall** omit that plugin; **when** the table is absent, **shall** treat all declared plugins as enabled.
- **When** a user without a role opens `/learning/teaching/`, the system **shall** redirect to `/accounts/login/?next=…`; **when** an enrolled learner posts to the description editor, **shall** answer 403.
- **When** an instructor (or a user with `course.manage`) edits a description, **shall** persist both `short_description` and `description`.
- **When** an enrolled learner submits a quiz answer, **shall** grade it, complete the attempt and return the score; **when** not enrolled, **shall** answer 403.
- **When** a quiz declares `max_attempts_per_day` and the learner exceeds it, **shall** answer 429 with `Retry-After`.
- **When** a course lesson resolves a YouTube/Vimeo URL, **shall** use `youtube-nocookie.com` / `player.vimeo.com` with `dnt=1`.
- **When** a participant sends a message, **shall** notify the other offline participants by email at most once.
- **When** an anonymous visitor opens `/chat/`, **shall** redirect to login.
- **Always**: `rg -n "#173B5C|#F26A21|structa\.cloud"` over the audited tree **shall** return no matches.
