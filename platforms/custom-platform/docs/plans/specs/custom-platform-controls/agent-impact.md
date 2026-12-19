# Agent and Path Impact — custom-platform-controls

## Agents

No agent IDs, instruction scopes or permissions change in this feature. Everything
lands inside the existing `build` (default) agent scope, governed by
`platforms/custom-platform/AGENTS.md` (project) and `platforms/AGENTS.md`
(platform tooling boundary).

## Before

- No agent definitions under `.opencode/agents/**` are added, moved or deleted.
- No `opencode.json` glob or permission entries are required for the touched paths.
- Instruction scopes that govern the work: `platforms/custom-platform/AGENTS.md`
  (rendering contract, fragments, commands, islands, tooling note), and the
  repository root `AGENTS.md`/`CLAUDE.md` for the workspace conventions.

## After

- Unchanged: no agent IDs, no instruction scopes, no `opencode.json` edits.
- Paths touched (all inside `platforms/custom-platform/`):

| Area | Paths | Nature |
|---|---|---|
| Backend core | `backend/core/` (`theme.py`, `models.py`, `admin.py`, `migrations/0001_initial.py`, `management/commands/plugins_enable.py`, `tests_plugins.py`, `tests_theme.py`) | shared theme, plugin toggles + tests |
| Backend settings/urls | `backend/settings.py`, `backend/urls.py` | Unfold app, `UNFOLD` dict, chat mount |
| Domain admin | `backend/apps/domain/admin.py` | Unfold operator surfaces |
| Chat app | `backend/apps/chat/**` (models, services, notifications, admin, views, urls, templates, migrations, tests) | new standalone app |
| Learning plugin | `backend/plugins/learning/{admin.py,fusion.py,urls.py,views/**,forms/**,templates/**,models/**,migrations/0007–0009,wagtail_hooks.py,management/commands/seed_learning.py}` | video/quiz schema, teaching surface |
| Public web layer | `backend/apps/pages/api.py`, `backend/apps/pages/templates/pages/partials/{header,footer}.html` | role flags, Operit branding |
| Product assets | `assets/static/css/{admin_theme,learning,chat}.css`, `assets/static/js/{learning-video,chat-composer}.js`, `assets/static/branding/operit/formints-logo-enhanced.svg`, `assets/static/favicon.svg` | hand-authored assets (not generated output) |
| Frontend | `frontend/src/components/layout/{Header,Footer}.astro`, `frontend/src/components/ui/{BrandMark,ProductLogo}.astro`, `frontend/src/styles/globals.css`, `frontend/public/static/branding/operit/formints-logo-enhanced.svg`, `frontend/public/favicon.svg`, `frontend/e2e/*.spec.ts`, `frontend/e2e/global-setup.ts` | branding, tokens, e2e |
| Generated asset | `assets/static/css/fusion.css` | **rebuilt** with `@tailwindcss/cli` from `globals.css` (never hand-edited) |
| Docs | `platforms/custom-platform/docs/**` (plans READMEs, `plans/controls-and-messaging.md`, `plans/specs/**`) | operator guide + spec |
| READMEs | `backend/apps/README.md`, `backend/plugins/README.md`, `backend/core/README.md`, per-app/per-plugin READMEs | tree, namespace and install guides |

## Path guards

- Keep `/chat/` mounted before the Wagtail catch-all.
- Keep `/learning/` on the `learning` namespace; do not double-register it at `/components/learning/` (`ROOT_MOUNTED` already skips that).
- `fusion.css` is generated: change `globals.css` and rebuild with
  `./node_modules/.bin/tailwindcss -i src/styles/globals.css -o ../assets/static/css/fusion.css --minify`.
- Do not introduce new dependencies (no new JS package, no Channels/WebSockets).
- Never commit or push; the repository keeps every change uncommitted for review.
