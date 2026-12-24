# Plan: Merge LMS into Custom Platform

## PL-001
Feature: Events Plugin
Phase: 1
Tags: PL-001, backend, events, plugin, structure
Depends on: 
Paths: platforms/custom-platform/backend/plugins/events/
Scope: Create new events plugin directory structure and copy core files from LMS
Change: Create apps.py, models.py, views/, services/, components.py, urls.py, wagtail_hooks.py, tests.py; copy Event, Registration, TicketTier models, services, views, components, templates from LMS
Sample: mkdir -p backend/plugins/events/{views,services,templates,fixtures,migrations,tests}
Verify: Directory structure exists, all files copied, syntax valid
Remarks: Foundation for events feature; depends on LMS source files existing. Follow-up: proceed to PL-002 for plugin registration.

## PL-002
Feature: Events Plugin
Phase: 1
Tags: PL-002, backend, events, plugin, registration, config
Depends on: PL-001
Paths: platforms/custom-platform/backend/plugins/__init__.py, settings.py, urls.py
Scope: Register events plugin in plugin system and Django settings
Change: Add events plugin to plugin registry; add to INSTALLED_APPS; include events URLs in root urls.py
Sample: Add 'plugins.events' to INSTALLED_APPS; path('events/', include('plugins.events.urls'))
Verify: Plugin loads, URLs resolve, no import errors
Remarks: Depends on PL-001; required for plugin to be discoverable. Follow-up: proceed to PL-003 for fixtures and migrations.

## PL-003
Feature: Events Plugin
Phase: 1
Tags: PL-003, backend, events, fixtures, migrations, data
Depends on: PL-001, PL-002
Paths: platforms/custom-platform/backend/plugins/events/migrations/, backend/plugins/events/fixtures/
Scope: Create initial migration and add events fixtures
Change: Run makemigrations for events; copy events.json from LMS fixtures; add fixture loading
Sample: python manage.py makemigrations events; python manage.py migrate; python manage.py loaddata events.json
Verify: Migration applies cleanly, fixtures load without errors, data accessible
Remarks: Depends on PL-001, PL-002; fixture IDs must not conflict. Follow-up: proceed to Phase 2 learning plugin enhancement.

## PL-004
Feature: Learning Plugin Enhancement
Phase: 2
Tags: PL-004, backend, learning, models, merge, migration
Depends on: PL-003
Paths: platforms/custom-platform/backend/plugins/learning/models.py, migrations/
Scope: Merge LMS learning models into custom-platform learning plugin
Change: Compare and merge Course, Enrollment, Progress, Certificate, Lesson, Quiz, Category, Tag, Specialization, Wishlist, Payment models; preserve custom-platform fields; generate migration
Sample: diff LMS models vs plugin models; create unified models.py; python manage.py makemigrations learning
Verify: Models complete, migration applies, no field conflicts
Remarks: High risk - model conflicts; use LMS as base, add custom-platform fields. Follow-up: proceed to PL-005 for views merge.

## PL-005
Feature: Learning Plugin Enhancement
Phase: 2
Tags: PL-005, backend, learning, views, merge, fragment-contract
Depends on: PL-004
Paths: platforms/custom-platform/backend/plugins/learning/views/
Scope: Merge LMS learning views into custom-platform learning plugin
Change: Compare and merge courses.py, enrollment.py, progress.py, certificates.py, lessons.py, quizzes.py, wishlist.py, payments.py, catalog.py, common.py, profile.py; keep LMS as base; add fragment contract integration
Sample: diff each view file; merge preserving LMS completeness + custom-platform fragments
Verify: All views import, URL routing works, fragment responses correct
Remarks: Depends on PL-004; custom-platform has fragment contract, LMS does not. Follow-up: proceed to PL-006 for templates merge.

## PL-006
Feature: Learning Plugin Enhancement
Phase: 2
Tags: PL-006, backend, learning, templates, merge, ui
Depends on: PL-005
Paths: platforms/custom-platform/backend/plugins/learning/templates/learning/
Scope: Copy and merge LMS learning templates into custom-platform learning plugin
Change: Copy course catalog, detail, enrollment, dashboard, lessons, quizzes, certificates templates; integrate with custom-platform base templates
Sample: cp -r LMS/learning/templates/* plugin/templates/learning/; update extends/include paths
Verify: Templates render, no missing template errors, UI consistent
Remarks: Depends on PL-005; template paths must match view expectations. Follow-up: proceed to PL-007 for static assets.

## PL-007
Feature: Learning Plugin Enhancement
Phase: 2
Tags: PL-007, frontend, learning, static, scss, js, assets
Depends on: PL-006
Paths: platforms/custom-platform/backend/plugins/learning/assets/static/styles/, assets/static/js/
Scope: Copy LMS learning SCSS and JS into custom-platform asset pipeline
Change: Copy _courses.scss, catalog.js; integrate with custom-platform SCSS/JS build
Sample: cp LMS/assets/static/styles/components/_courses.scss plugin/assets/static/styles/; update main.scss import
Verify: Assets compile, no build errors, styles apply correctly
Remarks: Depends on PL-006; asset pipeline differences between platforms. Follow-up: proceed to PL-008 for fixtures.

## PL-008
Feature: Learning Plugin Enhancement
Phase: 2
Tags: PL-008, backend, learning, fixtures, data, catalog
Depends on: PL-004
Paths: platforms/custom-platform/backend/plugins/learning/fixtures/
Scope: Add LMS learning fixtures to custom-platform learning plugin
Change: Create fixtures directory; copy courses.json, course_tags.json, specializations.json, medical_research_catalog.json, medical_research_curriculum.json; add fixture loading
Sample: mkdir -p plugin/fixtures; cp LMS/fixtures/*.json plugin/fixtures/; python manage.py loaddata plugin/fixtures/*.json
Verify: All fixtures load, no PK conflicts, data queryable
Remarks: Depends on PL-004; medical research catalog is unique LMS asset. Follow-up: proceed to PL-009 for profile templates.

## PL-009
Feature: Learning Plugin Enhancement
Phase: 2
Tags: PL-009, backend, learning, profile, templates, dashboard, ui
Depends on: PL-006
Paths: platforms/custom-platform/backend/plugins/learning/templates/profile/
Scope: Copy LMS profile templates to custom-platform learning plugin
Change: Copy dashboard, courses, certifications, settings, messages, modals, partials templates
Sample: cp -r LMS/assets/templates/profile/* plugin/templates/profile/
Verify: Profile pages render, navigation works, modals function
Remarks: Unique LMS asset; no equivalent in custom-platform. Follow-up: proceed to PL-010 for validation.

## PL-010
Feature: Learning Plugin Enhancement
Phase: 2
Tags: PL-010, backend, learning, validation, testing, integration
Depends on: PL-005, PL-006, PL-007, PL-008, PL-009
Paths: platforms/custom-platform/backend/plugins/learning/tests.py
Scope: Run tests and verify learning plugin works end-to-end
Change: Run make check, make test; verify courses, enrollment, progress, certificates, lessons, quizzes, wishlist, payments work
Sample: cd backend && make test TEST=plugins.learning.tests
Verify: All tests pass, no regressions, features functional
Remarks: Depends on PL-004 through PL-009; critical validation gate. Follow-up: proceed to Phase 3 dashboard integration.

## PL-011
Feature: Dashboard Integration
Phase: 3
Tags: PL-011, frontend, dashboard, astro, admin, integration
Depends on: PL-010
Paths: platforms/custom-platform/dashboard/
Scope: Copy and configure LMS Astro dashboard for custom-platform
Change: Copy dashboard/ to custom-platform/; update package.json, astro.config.mjs, API client for custom-platform backend; build and test
Sample: cp -r LMS/dashboard custom-platform/; npm install; npm run build
Verify: Dashboard builds, serves, API calls work, admin pages render
Remarks: New frontend app; may need separate dev server or build integration. Follow-up: proceed to Phase 4 frontend assets.

## PL-012
Feature: Frontend Assets & Templates
Phase: 4
Tags: PL-012, frontend, templates, blocks, components, pages, merge
Depends on: PL-011
Paths: platforms/custom-platform/assets/templates/, frontend/src/
Scope: Compare and copy unique templates from LMS assets to custom-platform
Change: Diff LMS assets/templates/{blocks,components,lms,pages,plugins} vs custom-platform; copy unique; remove duplicates keeping more complete
Sample: diff -r LMS/assets/templates custom-platform/assets/templates; cp unique files
Verify: No missing templates, no duplicates, rendering works
Remarks: LMS has extensive template library; custom-platform has fragment/island templates. Follow-up: proceed to PL-013 for static assets.

## PL-013
Feature: Frontend Assets & Templates
Phase: 4
Tags: PL-013, frontend, static, fonts, styles, images, assets
Depends on: PL-012
Paths: platforms/custom-platform/assets/static/, frontend/public/
Scope: Compare and copy unique static assets from LMS to custom-platform
Change: Diff fonts, styles, images; copy unique; update references
Sample: diff -r LMS/assets/static custom-platform/assets/static; cp unique
Verify: Assets load, no 404s, styles consistent
Remarks: LMS has compiled bundles; custom-platform has source SCSS. Follow-up: proceed to PL-014 for fixtures consolidation.

## PL-014
Feature: Fixtures Consolidation
Phase: 5
Tags: PL-014, backend, fixtures, data, consolidation, media
Depends on: PL-003, PL-008
Paths: platforms/custom-platform/backend/plugins/learning/fixtures/, backend/plugins/events/fixtures/, backend/assets/fixtures/
Scope: Copy and organize unique LMS backend fixtures
Change: Copy dump-data.json, research_publications.json, operit-lms-media.json, ctc-research-media.json, events.json; organize by plugin; resolve ID conflicts
Sample: mkdir -p backend/assets/fixtures; cp LMS/backend/assets/fixtures/*.json backend/assets/fixtures/
Verify: All fixtures load, no PK conflicts, media references valid
Remarks: Large fixtures; dump-data.json is comprehensive; media JSONs reference files. Follow-up: proceed to PL-015 for final validation.

## PL-015
Feature: Final Integration
Phase: 6
Tags: PL-015, backend, config, validation, testing, deployment, release
Depends on: PL-011, PL-012, PL-013, PL-014
Paths: platforms/custom-platform/backend/settings.py, urls.py, plugins/__init__.py
Scope: Update all configuration, run full test suite, verify deployment readiness
Change: Ensure all new apps/plugins in INSTALLED_APPS; URLs included; plugin registry complete; run make check, make test, migrations, fixture loading; verify learning, events, dashboard, profile
Sample: cd backend && make check && make test && python manage.py migrate && python manage.py loaddata all_fixtures
Verify: Zero test failures, all migrations applied, all fixtures loaded, all features functional
Remarks: Final gate; must pass before considering merge complete. Follow-up: document merge completion, update AGENTS.md.
