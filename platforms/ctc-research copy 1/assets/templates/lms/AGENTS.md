# Structa Learning Asset Templates — AI Agent Instructions

**Scope:** `Clients/structa.cloud/assets/templates/lms/`

Read `Clients/structa.cloud/backend/AGENTS.md` and the root `AGENTS.md` first. This is
Structa-owned learning presentation/compatibility template content.

New learning behavior belongs in `Clients/structa.cloud/backend/apps/learning/` and
its app templates. Keep this directory only for templates explicitly resolved
from the Structa asset tree; do not add obsolete `plugins/lms/` paths.

Preserve course, enrollment, progress, certification, search, and learner
profile context. Keep full-page and HTMX fragment responses compatible, use
`fragment_name` for fragment identifiers, `{% comp %}` for registered
components, BEM classes, and no IDs for styling. Check learning URL/viewset
callers and tests before changing template contracts.
