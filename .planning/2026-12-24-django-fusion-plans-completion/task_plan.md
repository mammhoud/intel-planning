# Task Plan — Django Fusion Plans Completion + Remote Sync (2026-12-24)

## Goal
Analyze every django-fusion-related plan, complete all remaining tasks under the
intel-planning workflow, sync local and remote branches across repositories, and
leave all checks green.

## Inventory of django-fusion plans

| Plan | Location | State | Remaining |
|---|---|---|---|
| django-fusion-recs-completion-2026-12-21 (pass 1) | projects/docs/plans/specs/ | done | 0 |
| django-fusion-completion-2026-12-21 (pass 2) | projects/docs/plans/specs/ | done | 0 |
| django-fusion-rust-routing-enhancements | projects/libs/plans/specs/ | done | 0 |
| django-fusion-async-bridge-crud-benchmarks | projects/docs/plans/specs/ (+ draft copy in projects/libs/plans/specs) | approved | PL-015..PL-018 |
| django-fusion-websocket-streaming-security | projects/docs/plans/specs/ (+ draft copy in projects/libs/plans/specs) | approved | PL-002..PL-027 (PL-001 done) |
| DF-PAGE-ENGINE-001 (Page Engine, usage/deprecation) | projects/libs/django-fusion/docs/plans/specs/ | designed (gated) | PL-274..PL-322 (49) |
| REC-01 Asset Stacks Phases 3-4 | task_plan_REC01.md (root) | in-progress | tests, builder integration, adoption |
| MERGE_PLAN (LMS → custom-platform) | MERGE_PLAN.md (root) | in-progress | validation + finish |

## Phases

### Phase 1: Baseline & remote analysis
- [x] Map repos, submodules, remotes, branches
- [x] Inventory django-fusion plans and pending tasks
- [x] Baseline checks (pytest 65 passed focused, cargo check ok)
- [x] Fetch remotes

### Phase 2: Async bridge spec completion
- [ ] Verify PL-001..PL-014 done
- [ ] PL-015 pip-audit in CI
- [ ] PL-016 cargo audit in CI
- [ ] PL-017 full test+lint+build verification
- [ ] PL-018 docs updates
- [ ] Close spec (progress/meta/learning log)

### Phase 3: WebSocket + Streaming + SSRF/TLS spec
- [ ] PL-001..PL-006 WebSocket M2 + conformance tests + CI combo matrix
- [ ] PL-007..PL-013 streaming client (Rust + Python + tests)
- [ ] PL-014..PL-018 SSRF/TLS config, Rust checks, tests
- [ ] PL-019..PL-022 permissions (already implemented — record evidence)
- [ ] PL-023..PL-025 benchmarks + install matrix (already implemented — record evidence)
- [ ] PL-026 dependency audit CI
- [ ] PL-027 docs (DF-040)
- [ ] Close spec

### Phase 4: REC-01 Asset Stacks Phases 3-4
- [ ] Verify presets/conditions/auto-inject/version skew/builder integration
- [ ] Add missing tests (test_asset_presets, conditions/variants, auto_inject, version_skew)
- [ ] Update task_plan_REC01.md and check

### Phase 5: DF-PAGE-ENGINE-001
- [ ] P0/P1 discovery artifacts (usage-matrix, deprecations, analysis)
- [ ] P2 page blueprint/composer/resolvers/actions/permissions
- [ ] P3 fusion.page()/fusion.resource()/routes/errors
- [ ] P4 providers (Django/HTMX/Unpoly/JSON), Wagtail adapter, Inertia spike
- [ ] P5 performance/security/support-matrix
- [ ] P6 docs, closeout
- [ ] Update progress/meta/gates

### Phase 6: MERGE_PLAN validation
- [ ] Audit custom-platform vs LMS merge items
- [ ] Run checks and mark completion

### Phase 7: Remote sync, checks, commit & push
- [ ] Full pytest, ruff, cargo check/test, docs checks
- [ ] Update all plan progress/meta
- [ ] Commit django-fusion, projects, root
- [ ] Merge/sync remote branches (including plan/page-engine-usage-deprecation)
- [ ] Push local and remote latest
