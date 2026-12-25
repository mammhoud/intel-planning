# Task Plan: Reorganize POS Plans, Unified Spec, Remove Done Tasks

## Goal
Reorder and organize all projects/POS/plans, create a unified intel-planning spec for all plans, remove all done tasks, keep roles/guides content, apply unified file rename, use latest intel-planning, update specs and plans files, push to latest.

## Phases

| Phase | Purpose | Status |
|-------|---------|--------|
| P0 | Inventory & analysis: catalog all plan files, identify done vs active, identify roles/guides content | complete |
| P1 | Create unified intel-planning spec structure (meta.json, plan.md, usecase.md, etc.) | complete |
| P2 | Reorganize projects/POS/plans directory: unified structure with active/, roles/, guides/, archive/, decisions/ | complete |
| P3 | Remove all done/completed tasks from plans | complete |
| P4 | Apply unified file rename convention (<category>-<description>.md) | complete |
| P5 | Update central docs/plans registry to match reorganized POS plans | complete |
| P6 | Update POS/docs/plans/specs with intel-planning unified spec | complete |
| P7 | Commit and push all changes | complete |

## Roles & Guides Content to Preserve
- **Roles:** PL-019 (three-edition product matrix), editions.md, edition-product-scope.md, 08-tenant-schemas.md, PL-020 (solo-standard-main merge), role gates/permissions
- **Guides:** runbooks-data-repair-and-recovery.md, dx-guide, PL-RESPONSIVE-responsive-design.md, PL-SEEDDEDUP-seed-deduplication.md, technical-specifications.md, delivery-status.md, release-readiness.md, planning-pos-delivery-status.md, planning-pos-edition-strategy.md

## Done Tasks to Remove
- Dev/Standard/Pro editions (marked done)
- M0-M9 phases (all done)
- Plan 17 (TS-first data layer - done)
- REC-01, REC-05 (django-fusion - complete)
- Various completed django-fusion plans

## Next Step
All work complete. Reports UI/UX intel-planning spec created under yahia/ and pushed to latest.