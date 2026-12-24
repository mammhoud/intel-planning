# Merge Plan: platforms/lms → platforms/custom-platform

## Overview
Merge the Operit LMS product into the Custom Platforms unified product, preserving all unique assets, fixtures, and features while removing duplicates.

## Merge Strategy

### 1. Backend - Learning Plugin Enhancement
- **Source**: `platforms/lms/backend/apps/learning/`
- **Target**: `platforms/custom-platform/backend/plugins/learning/`
- **Action**: Merge models, views, templates, fixtures from LMS learning app into existing learning plugin
- **Key additions from LMS**:
  - Course models (enhanced with medical research catalog)
  - Enrollment/progress tracking
  - Certificates
  - Lessons/quizzes
  - Wishlist
  - Payments integration
  - API endpoints
  - Fixtures (courses.json, course_tags.json, specializations.json, medical_research_catalog.json, medical_research_curriculum.json)
  - Templates (course catalog, details, enrollment, dashboard, lessons)

### 2. Backend - Events Plugin (NEW)
- **Source**: `platforms/lms/backend/apps/pages/events/`
- **Target**: `platforms/custom-platform/backend/plugins/events/` (NEW)
- **Action**: Create new events plugin with:
  - Event models (Event, Registration, Ticket tiers)
  - Registration/lifecycle/refund services
  - Organizer and public APIs
  - Event views and components
  - Wagtail hooks
  - Migrations
  - Tests
  - Templates

### 3. Backend - Profile Templates
- **Source**: `platforms/lms/assets/templates/profile/`
- **Target**: `platforms/custom-platform/backend/plugins/learning/templates/profile/` or similar
- **Action**: Copy profile templates (dashboard, courses, certifications, settings, messages, modals)

### 4. Backend - Fixtures
- **Source**: `platforms/lms/backend/assets/fixtures/` and `platforms/lms/backend/apps/learning/fixtures/`
- **Target**: `platforms/custom-platform/backend/plugins/learning/fixtures/` and `backend/plugins/events/fixtures/`
- **Action**: Copy unique fixtures (dump-data.json, research_publications.json, events.json, etc.)

### 5. Frontend - Dashboard Integration
- **Source**: `platforms/lms/dashboard/`
- **Target**: `platforms/custom-platform/dashboard/` (NEW) or integrate into frontend
- **Action**: Add dashboard as admin interface with:
  - Events, registrations, courses, analytics pages
  - AdminLayout, Skeleton components
  - API client

### 6. Frontend - Assets & Templates
- **Source**: `platforms/lms/assets/templates/`, `platforms/lms/assets/static/`
- **Target**: `platforms/custom-platform/assets/` and frontend/src/
- **Action**: Copy unique templates (blocks, components, pages) and static assets (fonts, styles)

### 7. Remove Duplicates
- Identify and remove duplicate files between the two codebases
- Keep the more complete/modern version

## Execution Order
1. Create events plugin structure
2. Merge learning plugin (models, views, templates, fixtures)
3. Add profile templates
4. Copy fixtures
5. Create dashboard
6. Copy unique frontend assets/templates
7. Update configuration (settings, urls, plugins registry)
8. Test