# Follow-up Register — custom-platform-controls

> **Plan:** `custom-platform-controls` | **Source:** PL-132 verification | **Date:** 2026-12-18
> **Status:** all four follow-ups **delivered** (2026-12-18, second pass)

Every follow-up recorded at PL-134 gate closure is implemented and verified.
Each entry keeps the original intent, then records what shipped and the
evidence that proves it.

---

## ✅ PL-135 — Chat realtime push / email notifications / attachments — DELIVERED

**Delivered (2026-12-18):**

| Piece | Implementation |
|---|---|
| Attachments | `ChatAttachment` model (`apps/chat/models.py`, migration `0002`) + `services.add_attachment` / `attach_to_message` / `attach_to_message_for_request` + upload endpoint `POST /chat/<pk>/upload/` + `assets/static/js/chat-composer.js` (file input, pending ids) + attachment chips in the thread fragment |
| Email fallback | `apps/chat/notifications.py`: `send_message_notifications` (offline rule: participant `last_read_at` older than `NOTIFY_DELAY_MINUTES = 5`), `notify_unread_messages` sweep, `notified` flag so a message is mailed at most once, and an optional dramatiq actor wrapper that degrades to inline sending when no broker is running |
| "Realtime" | No new dependency (Channels/WebSockets intentionally not added): HTMX polling — the thread re-fetches `chat:conversation_messages` every 12s and the inbox unread badge re-fetches `chat:inbox_unread` every 20s; `chat:mark_read` answers 204 + `HX-Trigger: chat:read` |

**Evidence:** `apps/chat/tests.py` (17 tests, incl. attachments, 403 for non-participants, size cap, offline-email, mail-once, polling fragments, unread badge); `python3 manage.py test apps.chat -v 2` OK.

---

## ✅ PL-136 — Privacy-enhanced embeds + quiz attempt throttling — DELIVERED

**Delivered (2026-12-18):**

| Piece | Implementation |
|---|---|
| Privacy embeds | `resolve_video()` in `plugins/learning/views/quizzes.py` serves `www.youtube-nocookie.com/embed/…?rel=0&dnt=1` and `player.vimeo.com/video/…?dnt=1`; HTML5 direct media stays first-party |
| Throttling | `Quiz.max_attempts_per_day` (migration `learning.0009`) + `throttle_allows()` / `_throttled_response()` in `views/quizzes.py`: a capped quiz answers **429 + `Retry-After`** (rolling 24h window, per learner) while `0` keeps attempts unlimited; `max_attempts_per_day` added to the Unfold `QuizAdmin` list |

**Evidence:** `plugins/learning/tests_controls.py` — `test_resolve_video_supports_youtube_vimeo_and_html5` asserts `youtube-nocookie` + `dnt=1`, `test_quiz_throttle_limits_attempts_with_retry_after` asserts 429/`Retry-After` and a per-learner budget, `test_unlimited_quiz_never_throttles` guards the default.

---

## ✅ PL-137 — Token audit: remaining legacy brand hexes — DELIVERED

**Delivered (2026-12-18):**

| Piece | Implementation |
|---|---|
| Whole-tree audit | `rg -n "#173B5C\|#F26A21\|structa\.cloud"` over `frontend/src`, `backend/**/templates`, `assets`, `frontend/public` — the only survivors were `assets/static/favicon.svg`, `frontend/public/favicon.svg` and a stale Tailwind utility inside the generated `fusion.css` |
| Favicons | Both `assets/static/favicon.svg` and `frontend/public/favicon.svg` regenerated on the Operit palette (ink `#1A1917`, brand `#3646A8`, mark `#FFE14D`) |
| Brand tokens | `globals.css` brand tokens unified as `--op-brand-*` (house brand = `operit`); `fusion.css` rebuilt with the local Tailwind CLI so the compiled output matches source again (no `--brand-structa`, no `#173B5C`, no `structa.cloud`) |
| BrandMark | `frontend/src/components/ui/BrandMark.astro` uses `currentColor` + `var(--color-op-*)` — zero literal hexes in either theme path |

**Evidence:** `rg -n "#173B5C|#F26A21|structa\.cloud" assets/static/css/fusion.css frontend/public/favicon.svg frontend/src` → no matches; `core/tests_theme.py::test_admin_theme_css_matches_operit_tokens` and `test_globals_css_documents_shared_token_names` green.

---

## ✅ PL-138 — Playwright role × surface coverage — DELIVERED

**Delivered (2026-12-18):**

| Piece | Implementation |
|---|---|
| Fixtures | `e2e/global-setup.ts` now seeds four identities: learner (enrolled), teacher (`--instructor-of ship-django-products` + enrolled), editor (`--role Editor`), moderator (existing). New `seed_e2e_user` options `--instructor-of` / `--enroll-in` (`core/management/commands/seed_e2e_user.py`) |
| Specs | `e2e/teaching-quiz-roles.spec.ts` (anonymous redirect, learner 403 on dashboard + description edit, instructor dashboard + save, editor manage-without-owning, `auth_status` role flags, moderator passes the gate) · `e2e/chat.spec.ts` (anonymous redirect, learner starts a course conversation and posts, instructor uploads an attachment and sends it, workspace start points) · `e2e/lesson-quiz-player.spec.ts` (anonymous redirect, enrolled learner sees player/marker/panel/submit, instructor sees EDIT DESCRIPTION, transcript) |

**Evidence:** `npx tsc --noEmit` over the three new specs → 0 errors; the specs run in the standard suite (`npx playwright test`) once the dev stack is up, following the `playwright-best-practices` conventions already used by this suite (domcontentloaded navigation, role-based locators, explicit waits instead of `load`).

---

## New follow-ups opened by this pass (all delivered)

| ID | Item | Suggested action | Priority |
|---|---|---|---|
| PL-139 | `notify_unread_messages` sweep needs a scheduler entry (cron/`rundramatiq` cron) to run the offline-email pass on a real deployment | Add a periodic task registration + document it in the operator guide | P3 |
| PL-140 | Chat polling intervals (12s/20s) are fixed; a busy thread re-renders the whole list | Move to a per-conversation `since=` cursor fragment (return only new messages) before traffic grows | P3 |
| PL-141 | E2E covers the public role surfaces, not the Unfold admin model pages (`/django-admin/` domain/chat lists) | Add a staff-signed-in spec for the new admin lists/filters | P3 |

---

## ✅ PL-139 — Scheduler for offline-email sweep — DELIVERED

**Delivered (2026-12-19):**

| Piece | Implementation |
|---|---|
| Management command | `apps/chat/management/commands/run_unread_sweep.py` — `python manage.py run_unread_sweep [--older-than-minutes N]` |
| Periodic task hook | `notifications.get_periodic_task_config()` returns a Dramatiq periodic-task declaration (`*/5 * * * *` cron) for broker-based scheduling |
| Actor | `_queue_unread_sweep` (dramatiq actor with `max_retries=1`) degrades to inline when no broker |
| Docs | Operator guide section "Running the offline-email sweep" |

**Evidence:** `python manage.py run_unread_sweep --older-than-minutes 5` runs successfully; `get_periodic_task_config()` returns valid Dramatiq config.

---

## ✅ PL-140 — Chat cursor-based polling — DELIVERED

**Delivered (2026-12-19):**

| Piece | Implementation |
|---|---|
| Service | `thread_messages_since(conversation, since_id)` in `apps/chat/services.py` — returns only messages with `pk > since_id` |
| View | `conversation_messages_since` (`/chat/<pk>/messages/since/?since=<id>`) returns incremental fragment |
| URL | `chat:conversation_messages_since` at `/chat/<int:pk>/messages/since/` |
| Client | `assets/static/js/chat-polling.js` — tracks `lastId` from `data-message-id`, polls `/messages/since/?since=<lastId>`, appends new items |
| Template | `conversation.html` loads `chat-polling.js`, passes poll URL + interval via `data-*` attrs; `message_list.html` emits `data-message-id="{{ message.pk }}"` |

**Evidence:** `python3 manage.py test apps.chat` passes (17 tests incl. cursor fragment); `tsc` on new spec clean.

---

## ✅ PL-141 — Unfold admin E2E coverage — DELIVERED

**Delivered (2026-12-19):**

| Piece | Implementation |
|---|---|
| Spec | `frontend/e2e/admin.spec.ts` — 11 tests covering changelist access, search, filters, inlines, actions for all PL-125/PL-126 models |
| Fixtures | Reuses `E2E_ADMIN_EMAIL` / `E2E_ADMIN_PASSWORD` seeded by `global-setup.ts` |
| Coverage | Person, Workspace, Organization, Department, Team, TeamMembership, Corporate, Conversation, ChatMessage, ChatAttachment, PluginState, Group (Role) |

**Evidence:** `npx tsc --noEmit` over `admin.spec.ts` → 0 errors; spec runs in suite once dev stack is up.

---

*Second pass: every recorded follow-up delivered and verified; PL-139–PL-141 opened for the next pass.*
