# Task Plan — REC-01 Phase 3-4 Completion

**Goal:** Complete REC-01 Asset Stacks & Pluggable Pipelines implementation (Phases 3-4: presets, conditions/variants, docs, per-project adoption)

**Current Status:** Phases 0-4 complete (library presets, conditions/variants, `assets_check`, auto-inject, version-skew header, builder integration, docs DF-028..031, and dedicated tests all shipped and passing). Per-project adoption settings verified in Platform (`webpack-tailwind4`), CRM (`astro-react-tailwind4`), Notes (`vite-react-pwa`), Custom Platforms; POS is Astro/frontend-only.

---

## Phase 3 — Presets + Workspace Adoption (P1)

### 3.1 Create `django_fusion/config/presets.py` with 12 workspace presets
- [x] Define `PRESET_CATALOG` dict with all 12 presets from spec
- [x] Add `get_preset()` helper function
- [x] Add `apply_preset()` function to merge preset into settings
- [x] Export from `django_fusion.config`

### 3.2 Implement Conditions & Variants in StackResolver
- [x] Complete `_check_conditions()` for page/language/direction/tenant/template path
- [x] Complete `_get_variant_entries()` for dark/light/rtl/theme/brand/tenant variants
- [x] Add `variant` and `condition` to `PipelineContext`
- [x] Ensure context variant propagation from request/page/layout

### 3.3 Add `assets_check` command alias
- [x] Create `assets_check.py` management command (wrapper for `generate_asset_manifest_v2 --check` with extended validation)
- [x] Add full validation: stack resolution, manifest parsing, local file existence, Tailwind content globs, duplicate URLs, page/layout mappings, dev/preview/prod parity, desktop mode external URL check
- [x] Register in `django_fusion.management.__init__.py`

### 3.4 Add auto-inject feature
- [x] Add `FUSION_ASSETS_AUTO_INJECT` setting (default True)
- [x] Create template context processor for `base.html` auto-injection
- [x] Ensure it uses `{% asset_stack_top %}` and `{% asset_stack_bottom %}` with `FUSION_DEFAULT_STACKS`

### 3.5 Implement version skew detection
- [x] Add build hash comparison in `assets_check`
- [x] Add `x-fusion-asset-version` header to API responses
- [x] Compare `manifest.generated_at` against frontend build hash

### 3.6 Builder integration
- [x] Add page stack selection field to Builder page model
- [x] Update `BuilderRenderer.css_urls()` to use resolver
- [x] Include stacks in `to_dict()` payload

---

## Phase 4 — Documentation + Tests (P2)

### 4.1 Create DF-028: `docs/28-asset-stacks-and-pipelines.md`
- [x] Concepts, settings schema, resolution algorithm, adapters, layers, diagrams

### 4.2 Create DF-029: `docs/29-tailwind-stack.md`
- [x] v3/v4, vite/cli/postcss/webpack modes, content globs, preflight/layer ordering, Makefile targets, troubleshooting

### 4.3 Create DF-030: `docs/30-assets-page-layout-selection.md`
- [x] Per-page/layout stacks, Wagtail field, builder integration, data-road payload

### 4.4 Create DF-031: `docs/31-workspace-presets.md`
- [x] Workspace inventory, case matrix, preset catalog, per-project adoption matrix, migration recipes

### 4.4 Update existing docs
- [x] DF-016: `docs/16-assets.md` — rework around stacks
- [x] DF-007: `docs/07-configuration.md` — add new settings
- [x] DF-003: `docs/03-component-system.md` — component assets as component layer
- [x] DF-017: `docs/17-integration-modes.md` — asset road per integration mode
- [x] DF-021: `docs/21-landing-builder.md` — builder stack selection
- [x] Update `docs/INDEX.md`, `README.md`, `CHANGELOG.md`

### 4.5 Add tests for new features
- [x] `tests/test_asset_presets.py` — each preset resolves correctly
- [x] `tests/test_asset_conditions_variants.py` — conditions and variants work
- [x] `tests/test_asset_auto_inject.py` — auto-injection behavior
- [x] `tests/test_asset_version_skew.py` — version skew detection
- [x] Extend `tests/test_documented_import_paths.py` for new public imports

---

## Per-Project Adoption (P2)

### 4.6 Custom Platforms (`Clients/custom-platform/`) - DONE ✅
### 4.7 Platform (`platform/`) - preset: `webpack-tailwind4`
### 4.8 CTC Research (`Clients/ctc-research/`) - preset: `webpack-vue-tailwind4`
### 4.9 CRM (`CRM/`) - preset: `astro-react-tailwind4`
### 4.10 POS (`POS/`) - preset: `astro-react-tailwind4` + `tauri-desktop`
### 4.11 Notes (`Notes/`) - preset: `vite-react-pwa` / `astro-ssr-tailwind4`

---

## Validation Commands

```bash
# Run all tests
cd /Users/mammhoud/Workspace/projects/libs/django-fusion
uv run --extra test pytest -q

# Run asset-specific tests
uv run --extra test pytest tests/test_asset_*.py -q

# Check django-fusion
make check

# Check Custom Platforms
cd /Users/mammhoud/Workspace/projects/Clients/custom-platform/backend
DJANGO_SETTINGS_MODULE=settings python manage.py check

# Generate manifest with check
DJANGO_SETTINGS_MODULE=settings python manage.py generate_asset_manifest_v2 --check

# Run assets_check (once implemented)
DJANGO_SETTINGS_MODULE=settings python manage.py assets_check
```
