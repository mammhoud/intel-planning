---
name: operit-backend
description: "Operit backend conventions — Django + Wagtail + django-fusion. Use for any backend work in this monorepo: models, services, viewsets/PageHandlers, HTMX fragments, {% comp %} components, routing, migrations, and management commands. Encodes the real package architecture (src/django_fusion/comp, routes, fragments, core), product app layout (models/services/handlers/api), canonical django_fusion.* imports (no re-export shims), and the repo's validation workflow (make check / manage.py check / pytest). Always resolve paths through operit-workspace before writing one down."
tags: [django, wagtail, django-fusion, backend, htmx, python, operit]
argument-hint: "<backend feature or area>"
---

# Operit Backend — Django/Wagtail/django-fusion Conventions

## 1. Skill Meta

**Name:** Operit Backend
**Companion skills:** `operit-workspace` (resolve every path first) · `operit-docs` (documentation consequences) · `operit-industrial-ui` (the rendered layer).
**Description:** The repo's backend engineering standards. Most web products
run Django + Wagtail + django-allauth + HTMX on top of the local `django-fusion`
framework. This skill encodes where code belongs, how the framework is used, and
how to validate changes.

## 2. Where Code Belongs (ownership)

- **Product code** → the owning product. Resolve the product with
  `operit-workspace` before writing the path; in this checkout Structa unified
  lives at `Clients/structa.cloud/` and CTC at `Clients/ctc-research/`.
- **Shared Django settings** → each product's `configs/` ONLY when multiple
  products genuinely consume the same behavior.
- **Shared framework behavior** → the `django-fusion` entity (its package root is
  `src/django_fusion/`; component registry, viewsets, fragments, forms, tables,
  routing). Check its scoped `AGENTS.md` and `docs/` before reaching for a
  framework feature — the framework may already provide it.
- **Product app layout** — prefer existing boundaries: `models`, `services`,
  `handlers`, `api`, `components`, `management`, `domain`. Do not grow large view
  functions into service layers.
- **Canonical imports:** `from django_fusion.comp import …`,
  `from django_fusion.routes import …`, `from django_fusion.fragments import …` —
  import the real symbol from its owning module. **No re-export shims, alias
  modules, or forwarding `__init__.py` re-exports.** Delete empty/forwarding-only
  modules rather than leaving placeholder `__init__.py` files.

The framework package layout is authoritative in its own `AGENTS.md`; read it
rather than trusting a list here, because it is maintained next to the code it
describes.

## 3. Core Patterns

### Request flow
```
→ project urls.py → middleware (sessions, auth, CSRF, locale, HTMX, site middleware)
→ PageHandler / Viewset / Wagtail page / API endpoint
→ model / service / query layer
→ template, fragment, JSON, or stream response
```

### Templates & components
- Use `{% comp "name" /%}` for registered django-fusion components (with `{% prop %}`, `{% slot %}`, `{% var %}`).
- Use `{% include %}` ONLY for genuinely dynamic template names or local includes that are not registered components.
- Use `fragment_name` for fragment identifiers and context keys.
- Preserve Wagtail context, translation tags, permissions, and HTMX attributes.
- BEM-style classes for reusable UI; never use IDs for styling.

### Dual rendering
Structa and Operit use a render-first/data-API contract: a request may
receive complete server-rendered HTML, an HTMX fragment, or JSON for an Astro
client. Preserve explicit endpoint contracts and headers. Do NOT replace a
server-rendered fragment with a client-only mock.

### Background work
PostgreSQL is the primary relational DB; Redis backs queues/cache (Celery/Dramatiq
workers). Do not run migrations, destructive fixture loads, or production
commands against a shared environment without explicit user direction.

## 4. Validation Workflow (narrowest first)

Resolve the product first, then run from inside it — the product's own `Makefile`
is the reliable command surface:

```bash
# Django lint + system check, inside the owning product's backend
cd <resolved product-backend path> && make check      # ruff + manage.py check
python manage.py check

# Focused tests
cd <resolved product-backend path> && make test

# Framework tests
cd <resolved django-fusion path> && uv run pytest
```

Because this checkout has no root `Makefile`, prefer the product-scoped
`Makefile` or `Justfile` over a workspace-wide `make`. `Justfile` delegates to
`Makefile.deploy`; read the target before running it. Never run migrations or
fixture loads against shared environments without explicit permission.

Report any checks you couldn't run.

## 5. Change Checklist (backend)

- [ ] Read the nearest `AGENTS.md` (root → project → product → backend).
- [ ] Resolved the owning product and current path via `operit-workspace` (never
      assumed `libs/django-fusion`, `Clients/platform`, or any remembered path).
- [ ] Read the framework's scoped `AGENTS.md`/`docs/` before adding a framework feature.
- [ ] Searched for existing helpers/components/routes/services (`grep -r` — `rg`
      is not installed in this environment).
- [ ] Imported real symbols from `django_fusion.*` — no re-export shims.
- [ ] Kept business logic in services/managers/domain, not in view functions or templates.
- [ ] Used `{% comp %}` for registered components, `fragment_name` for fragment identifiers.
- [ ] Ran the narrowest check (`make check` / `python manage.py check` / targeted pytest) and reported results.
- [ ] Updated the relevant docs (see `operit-docs`) if routes, models, or contracts changed.
- [ ] Reviewed diff for stale paths, secrets, scope leakage into other products.

## 6. Common Path Traps (checked, not remembered)

These have each been wrong in this tree at least once. Verify with
`operit-workspace`, do not trust the list:

| Assumed | Reality in this checkout |
| --- | --- |
| `libs/django-fusion` | lives under `projects/libs/django-fusion` |
| `Clients/platform` | `projects/platform` |
| root `Makefile` dispatcher | absent; use the product `Makefile` or `Justfile` |
| `rg` for search | not installed — use `grep -r` |

The point of the table is the shape, not the rows: when the tree moves, the rows
change and the resolver catches it.