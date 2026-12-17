# Structa Asset Templates — AI Agent Instructions

**Scope:** `Clients/structa.cloud/assets/templates/`

Read `Clients/structa.cloud/backend/AGENTS.md` and the root `AGENTS.md` first. These
are Structa-owned asset templates, not automatically shared templates for every
Operit Custom Platform Research product.

## Role and resolution

This directory may be included by Structa settings as a project asset template
root. Verify the active `TEMPLATES['DIRS']` and app loaders before relying on a
specific precedence. In general, the intended ownership order is:

```text
Structa backend/templates/             # deliberate site-root overrides
Structa backend/apps/**/templates/     # app-owned templates
Structa assets/templates/              # Structa asset/template source
libs/django-fusion/.../templates/    # framework fallback
```

Do not document this directory as `assets/templates/`; that is a
separate path. Do not place Structa Landing, Syntara, or POS templates here.

## Rules

- Keep templates specific to Structa assets, branding, content blocks, and
  project-owned presentation.
- Preserve Wagtail `value`/StreamField contracts and Django context names.
- Use `{% comp %}` for registered django-fusion components and
  `{% include_block %}` for Wagtail blocks.
- Use `fragment_name` for HTMX fragments and context keys.
- Preserve i18n, permissions, escaping, and full-page/fragment behavior.
- Use BEM classes; never use IDs for styling.
- Search for an existing component and check the nearest scoped AGENTS file
  before adding a duplicate.
