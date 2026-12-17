# Structa Profile Asset Templates — AI Agent Instructions

**Scope:** `Clients/structa.cloud/assets/templates/profile/`

Read `Clients/structa.cloud/backend/AGENTS.md` and the root `AGENTS.md` first. New
profile behavior belongs in the active profile app under
`Clients/structa.cloud/backend/apps/pages/profile/` when enabled. This asset folder
is for Structa-specific templates explicitly loaded from the asset tree.

Preserve user/profile context, authorization, forms, notifications, HTMX
targets, translations, and MFA/security state. Use `{% comp %}` for registered
components, `fragment_name` for fragments, BEM classes, and no styling IDs.
Check the profile views/URLs and tests before changing markup or context.
