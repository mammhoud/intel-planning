# Use Case: Merge LMS into Custom Platform

## Summary
Merge the Operit LMS product (`platforms/lms`) into the Custom Platforms unified product (`platforms/custom-platform`), preserving all unique assets, fixtures, and features while removing duplicates.

## Actors
- Platform Engineer (executing the merge)
- Product Owner (validating feature completeness)
- QA Engineer (verifying merged functionality)

## Preconditions
- Both platforms use Django 5.2 + Wagtail 7.4 + django-fusion + Astro 5 stack
- `platforms/custom-platform` has fragment contract, islands, HTMX navigation, plugin system
- `platforms/lms` has learning app, courses, certificates, events, dashboard
- Both have similar backend/frontend/asset structures

## Postconditions
- Single unified platform at `platforms/custom-platform`
- All LMS learning features (courses, enrollment, progress, certificates, wishlist) integrated into learning plugin
- Event management as new events plugin
- Dashboard integrated as admin interface
- All unique fixtures and assets preserved
- Duplicate files removed
- All tests pass

## Acceptance Criteria (EARS)

### UC-01: Learning Plugin Enhancement
**WHEN** the merge is complete  
**THEN** the custom-platform learning plugin SHALL contain all LMS learning models, views, templates, and fixtures  
**AND** courses, enrollment, progress tracking, certificates, lessons, quizzes, wishlist, payments SHALL work  
**AND** medical research catalog/curriculum fixtures SHALL be available

### UC-02: Events Plugin Creation
**WHEN** the merge is complete  
**THEN** a new events plugin SHALL exist at `backend/plugins/events/`  
**WITH** Event, Registration, Ticket models  
**AND** registration/lifecycle/refund services  
**AND** organizer/public APIs  
**AND** event views, components, Wagtail hooks  
**AND** events fixtures

### UC-03: Dashboard Integration
**WHEN** the merge is complete  
**THEN** the LMS dashboard SHALL be available as admin interface in custom-platform  
**WITH** events, registrations, courses, analytics pages  
**AND** AdminLayout, Skeleton components  
**AND** API client

### UC-04: Profile Templates
**WHEN** the merge is complete  
**THEN** profile templates (dashboard, courses, certifications, settings, messages, modals) SHALL be available

### UC-05: Fixtures Preservation
**WHEN** the merge is complete  
**THEN** all unique fixtures from both platforms SHALL be preserved  
**INCLUDING** dump-data.json, research_publications.json, events.json, courses.json, course_tags.json, specializations.json, medical_research_catalog.json, medical_research_curriculum.json

### UC-06: Frontend Assets
**WHEN** the merge is complete  
**THEN** unique frontend templates (blocks, components, pages) and static assets (fonts, styles) from LMS SHALL be integrated

### UC-07: Duplicate Removal
**WHEN** the merge is complete  
**THEN** duplicate files between platforms SHALL be removed  
**KEEPING** the more complete/modern version

### UC-08: Configuration Updates
**WHEN** the merge is complete  
**THEN** settings.py, urls.py, plugins registry SHALL be updated to include new apps/plugins
