# Analysis — Custom-platform controls, chat and video-moment quizzes

Analysis engine: grep. Baseline measured on 2026-12-18 before any edit.

## Paths measured

| Area | Finding |
|---|---|
| `backend/settings.py` | `INSTALLED_APPS` did **not** include `unfold`; no `UNFOLD` dict. `apps.chat` absent. `django_dramatiq` + Redis broker already configured (used later for PL-135). |
| `backend/urls.py` | `/learning/` mounts the django-fusion `LearningApplication` with namespace `learning`; `/django-admin/` (Django) and `/admin/` (Wagtail) are distinct; Wagtail is last (catch-all). |
| `backend/core/` | `catalogue.py` declares `PLUGINS`/`ROOT_MOUNTED`/`enabled_plugins()`; no models, no admin module. |
| `plugins/learning/` | `models/quiz.py` already had `Quiz/QuizQuestion/QuizChoice/QuizAttempt/QuizAnswer` (migration `0007`); `Lesson` had no video fields (migration frontier `0006_coursetranslation` + `0007`). 41 tests in `tests.py`. |
| `apps/domain/` | Models exist (`Person`, `Workspace`, `Team`, `TeamMembership`, `Organization`, `Department`, `Corporate`) with Wagtail snippets; no Django admin module. |
| `apps/pages/partials/{header,footer}.html` | Hardcoded `#173B5C`/`#F26A21` cloud/cube SVG + `structa.cloud` wordmark. |
| `frontend/src/components/{layout,ui}/` | Same legacy palette + wordmark in `Header.astro`/`Footer.astro`; `BrandMark.astro` built from literal hexes. |
| `frontend/public/favicon.svg`, `assets/static/favicon.svg` | Legacy palette. |
| `assets/static/css/fusion.css` | Generated Tailwind output containing `--brand-structa` tokens and a stale `.text-[#173B5C]` utility. |

## Baseline commands (recorded truth)

```bash
cd platforms/custom-platform/backend
python3 manage.py check                 # exit 0, 1 pre-existing templates.W003 warning
python3 manage.py makemigrations --check --dry-run   # "No changes detected"
python3 manage.py test plugins.learning -v 2         # Ran 41 tests ... OK
```

## Design constraints discovered

1. **`Workspace` has no `slug` and no int pk** — its primary key is a UUID, so chat workspace URLs must use `<uuid:workspace_id>`.
2. **`core.permissions.can()`** is the single permission entry point; roles are Django groups named `"<role> Group"` with aliases (`Editor`, `Moderator`, `Author`). `course.manage → learning.change_course`.
3. **`LearningApplication`** already exposes `urls.py`-shaped patterns; new learning routes belong there (namespace `learning`).
4. **django-fusion mounts plugins**; `ROOT_MOUNTED = {"learning"}` prevents a duplicate `learning` namespace at `/components/learning/`.
5. **The `components` template-tag warning is pre-existing** (two template tag modules share the name) and was left untouched by design.
6. **`bun` is not installed on this host**; frontend verification uses the locally installed `node_modules/.bin/{astro,tailwindcss,tsc,playwright}` binaries instead.
7. **Generated CSS is rebuilt, not hand-edited**: `fusion.css` is produced by `@tailwindcss/cli` from `frontend/src/styles/globals.css`.

## Verification strategy

- `manage.py check` after every admin/model edit (unfold admin errors surface here: `admin.E039`, `admin.E108`/`E116` for bad list_display/list_filter).
- `makemigrations --check --dry-run` after every model/migration edit.
- Targeted test modules: `core`, `apps.chat`, `plugins.learning`.
- `manage.py fragment_contract --check` for the fragment contract.
- Static finder + `reverse()` smoke checks in Python.
- `rg` audits for legacy brand hexes.
- Playwright specs for the role × surface matrix.
