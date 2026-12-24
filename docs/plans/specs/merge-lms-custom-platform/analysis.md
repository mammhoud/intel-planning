# Analysis: Merge LMS into Custom Platform

## Current State

### platforms/custom-platform (Target)
- **Backend**: Django apps + plugins architecture
  - `backend/apps/handlers/` - Fragment contract, HTMX navigation
  - `backend/apps/pages/` - Product preview, privacy, FAQ, partials
  - `backend/apps/content/` - Newsletter, blocks
  - `backend/plugins/learning/` - Courses, enrollment, wishlist (partial)
  - `backend/plugins/ecomm/` - Cart, orders
  - `backend/plugins/` - Plugin system with registry
- **Frontend**: Astro + islands + HTMX
- **Assets**: SCSS, compiled CSS, images, JS (chat, video, polling)

### platforms/lms (Source)
- **Backend**: Django apps architecture
  - `backend/apps/learning/` - Full LMS: courses, enrollment, progress, certificates, lessons, quizzes, wishlist, payments, catalog
  - `backend/apps/pages/events/` - Events, registrations, tickets, lifecycle, refunds
  - `backend/apps/pages/` - Blog, profile, accounts, products
  - `backend/apps/content/` - Search, tasks
  - `backend/apps/handlers/` - Request handlers, renderers
  - `backend/apps/auth/` - Allauth adapters
- **Frontend**: 
  - Astro dashboard (`dashboard/`) - Admin interface
  - Templates in `assets/templates/` - Profile, blog, components, LMS, pages, plugins
- **Fixtures**: Extensive fixtures in `backend/assets/fixtures/` and `backend/apps/learning/fixtures/`

## Key Differences

| Aspect | custom-platform | lms |
|--------|----------------|-----|
| Architecture | Plugin-based | App-based |
| Learning | Partial (plugin) | Full (app) |
| Events | None | Full (pages/events) |
| Dashboard | None | Astro admin |
| Profile | Basic partials | Full dashboard |
| Fixtures | None | Extensive |
| Fragment Contract | Yes | No |
| Islands/HTMX | Yes | Partial |

## Merge Strategy

### 1. Learning: Merge LMS app → custom-platform plugin
**Source**: `platforms/lms/backend/apps/learning/`
**Target**: `platforms/custom-platform/backend/plugins/learning/`

**Files to merge**:
- Models: Course, Enrollment, Progress, Certificate, Lesson, Quiz, Category, Tag, Specialization, Wishlist, Payment
- Views: courses.py, enrollment.py, progress.py, certificates.py, lessons.py, quizzes.py, wishlist.py, payments.py, catalog.py
- Templates: course catalog, detail, enrollment, dashboard, lessons, quizzes, certificates
- Fixtures: courses.json, course_tags.json, specializations.json, medical_research_catalog.json, medical_research_curriculum.json
- Static: SCSS components, JS catalog

**Conflicts**: custom-platform already has views/courses.py, enrollment.py, wishlist.py, common.py, profile.py
**Resolution**: Keep LMS versions (more complete), merge unique custom-platform features

### 2. Events: Create new plugin
**Source**: `platforms/lms/backend/apps/pages/events/`
**Target**: `platforms/custom-platform/backend/plugins/events/` (NEW)

**Files to copy**:
- Models: Event, Registration, TicketTier
- Services: registrations.py, lifecycle.py, refunds.py
- Views: api.py (organizer + public)
- Components: components.py
- URLs, Wagtail hooks
- Migrations
- Tests
- Templates

### 3. Dashboard: Integrate Astro admin
**Source**: `platforms/lms/dashboard/`
**Target**: `platforms/custom-platform/dashboard/` (NEW) or `frontend/src/admin/`

### 4. Profile Templates: Copy to learning plugin
**Source**: `platforms/lms/assets/templates/profile/`
**Target**: `platforms/custom-platform/backend/plugins/learning/templates/profile/`

### 5. Fixtures: Consolidate
**Source**: Multiple fixture directories
**Target**: Organized under respective plugins

### 6. Frontend Assets: Copy unique templates
**Source**: `platforms/lms/assets/templates/` (blocks, components, LMS, pages, plugins)
**Target**: `platforms/custom-platform/assets/templates/` and `frontend/src/`

## Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|------------|
| Model conflicts (Course, Enrollment) | High | Use LMS models as base, add custom-platform fields |
| View/template conflicts | Medium | Compare line-by-line, keep more complete |
| URL routing conflicts | Medium | Namespace properly, test all routes |
| Fixture ID collisions | Low | Use UUIDs, separate fixture loading |
| Plugin registration | Low | Follow existing plugin pattern |
| Settings/INSTALLED_APPS | Low | Add new plugins to registry |
