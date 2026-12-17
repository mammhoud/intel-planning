# Platform Project — Path Fixes & Plan Report

**Generated:** 2026-12-15  
**Scope:** Custom Platforms Dev (multi-tenant platform) — runtime `structa-dev`

---

## 1. Path Corrections

### Current Filesystem Reality

| What AGENTS.md Says | Actual Path | Notes |
|---|---|---|
| `Clients/platform/` | `platform/` (repo root submodule) | The Platform project lives at **repo root**, not under `Clients/` |
| `structa-dev/` | `Platform/` (or `platform/`) | Directory name is `Platform` (capitalized); submodule is `platform` (lowercase) — same inode on macOS case-insensitive FS |

### Correct Canonical Paths

```
# Repository root
/Users/mammhoud/Workspace/projects/
├── platform/                    # ← SUBMODULE (git submodule, branch: main)
│   ├── frontend/                # Astro 5 + Tailwind 4 + HTMX + Alpine.js
│   ├── backend/                 # Django 5.2 + Wagtail 7.4 + django-fusion
│   ├── assets/                  # Product SCSS, compiled CSS, images/media
│   ├── configs/                 # YAML config cascade
│   ├── templates/               # Template overrides
│   ├── docs/                    # Project docs + plans (docs/plans/ symlink)
│   ├── docker-compose.yml
│   ├── Makefile
│   ├── AGENTS.md                # ← NEEDS PATH FIXES
│   ├── CHANGELOG.md
│   └── README.md
├── Clients/
│   └── custom-platform/         # Unified Custom Platforms (structa-main)
├── POS/, CRM/, CMS/, Notes/     # Other submodules
├── libs/django-fusion/
├── application/
└── docs/plans/
    ├── custom-platforms-dev/    # Platform plans (canonical)
    │   ├── README.md
    │   ├── backend-multitenant.md
    │   └── platform-program.md
    └── custom-platforms/        # Unified product plans
```

### Files Requiring Path Fixes

| File | Current (Wrong) | Correct |
|---|---|---|
| `Platform/AGENTS.md` line 3 | `Clients/platform/` | `platform/` |
| `Platform/AGENTS.md` line 11-37 | `structa-dev/` tree | `Platform/` tree (same structure) |
| `Platform/AGENTS.md` line 52 | `cd Clients/platform` | `cd platform` |
| `Platform/AGENTS.md` line 118 | `cd projects && make run-dev WEBSITE=structa-dev` | `cd .. && make run-dev WEBSITE=structa-dev` (from platform dir) |
| `Platform/README.md` line 140 | `../docs/plans/custom-platforms/` | `../../docs/plans/custom-platforms/` |
| `Platform/README.md` line 154 | `../Clients/custom-platform/README.md` | `../Clients/custom-platform/README.md` ✓ (relative from Platform/) |
| `Platform/CHANGELOG.md` line 17 | `../docs/plans/custom-platforms/README.md` | `../../docs/plans/custom-platforms/README.md` |

### Makefile Targets (from repo root)

```bash
# From repo root (/Users/mammhoud/Workspace/projects)
make check WEBSITE=structa-dev      # Runs platform checks
make run-dev WEBSITE=structa-dev    # Starts platform dev servers
make migrate WEBSITE=structa-dev    # Runs platform migrations

# From platform/ directory
make dev                            # Astro frontend :4321
make check                          # Astro diagnostics
make build                          # CSS + Astro production build
make backend-migrate                # Django migrations
make backend-seed                   # Seed pages + learning content
make backend-dev                    # Django :8074
make backend-check                  # Django system checks
make backend-test                   # Backend tests

# From platform/backend/
make migrate
make seed
make check
make test
```

---

## 2. Plan Inventory

### Platform Project Plans (in `Platform/docs/plans/`)

| File | Status | Description |
|---|---|---|
| `platform-components-profile-admin.md` | **Active** (P0/P1 delivered) | Component variants, Lexend theme, 5-tab profile, FlyonUI admin workspace, subscription website/backend, integrations, canvas |
| `platform-design-variations.md` | Reference | Design variation catalog |
| `role-access-subscription-redirect.md` | Planned | Role/access/subscription redirect logic |
| `apps-packages-cloud-delivery.md` | Reference | App delivery, downloads, KIOSK, installer signing |
| `subscriptions-seats-payments.md` | Reference | Subscription billing, seats, payments |
| `testing-admin-and-e2e.md` | Reference | Admin + E2E testing strategy |
| `theme-restyle-frontend-backend.md` | Reference | Theme restyle waves W0-W8 |

### Canonical Plans (in `docs/plans/custom-platforms-dev/`)

| File | Category | Priority | Status | Owner |
|---|---|---|---|---|
| `backend-multitenant.md` | Backend | P0 | **Complete** (Phase 0-2 done; Phase 2 proven on PostgreSQL) | Mahmoud |
| `platform-program.md` | Planning | P1 | **Active** (Phases 2-8 scoped) | Moustafa |

### Platform Program Phases (from `platform-program.md`)

| Phase | Deliverable | Status |
|---|---|---|
| 0 | Project structure, settings, middleware scaffold | ✅ Done |
| 1 | Tenant model, schema split declaration | ✅ Declared, unproven on PG |
| 2 | Schema-per-tenant split (PostgreSQL) | ✅ **Done** (verified end-to-end: `CREATE SCHEMA` + `migrate` via `schema_context` + Wagtail site/HomePage seeding + FK-safe HomePage creation) |
| 3 | Tenant authentication & middleware | 📋 Planned |
| 4 | CMS seeding per tenant | 📋 Planned |
| 5 | Dramatiq lifecycle per tenant | 📋 Planned |
| 6 | Astro surface for tenant workspaces | 📋 Planned |
| 7 | Traefik multi-tenant routing | 📋 Planned |
| 8 | Integration tests & acceptance | 📋 Planned |

### Active Planning Work (`.planning/`)

| Directory | Status | Files |
|---|---|---|
| `.planning/2026-12-03-operit-custom-software-product-pages/` | Active | `task_plan.md`, `findings.md`, `progress.md` |
| `.planning/.active_plan` | → `2026-12-03-operit-custom-software-product-pages` | |

---

## 3. Current Component State (Platform Frontend)

### UI Primitives (`frontend/src/components/ui/` — 52 components)

**Already implemented (matching P0/P1 from plan):**
- `Alert.astro`, `Avatar.astro`, `Badge.astro`, `Tabs.astro`, `Table.astro`, `Pagination.astro`
- `Dropdown.astro`, `Drawer.astro`, `Field.astro`, `Input.astro`, `Textarea.astro`, `Select.astro`
- `Checkbox.astro`, `Radio.astro`, `Switch.astro`, `FormError.astro`
- `Progress.astro`, `StatusDot.astro`
- `Button.astro`, `Card.astro`, `Modal.astro`, `Accordion.astro`
- `Breadcrumb.astro`, `SearchBar.astro`, `Toast.astro`
- `Pagination.astro`, `Tabs.astro`, `Table.astro`

**Missing from P0 backlog (§5 of plan):**
- `DataTable` (sortable head, sticky, empty state, row actions) — distinct from `Table.astro`

### Blocks (`frontend/src/components/blocks/` — 13 components)

### Layout (`frontend/src/components/layout/`)

---

## 4. Backend State (Platform Backend)

### Apps Structure (`backend/apps/`)

| App | Purpose | Status |
|---|---|---|
| `content/` | StreamField blocks + content APIs | Active |
| `pages/` | Wagtail page models, APIs, migrations, tests | Active |
| `handlers/` | PageHandlers, URL applications, middleware | Active |
| `learning/` | Catalog, enrollment, progress, learner flows | Active |
| `components/` | Templatetag helpers | Active |
| `domain/` | Shared domain model layer | Active |
| `auth/` | Allauth adapters + auth integration | Active |
| `tasks/` | Background task execution | Active |
| `tenants/` | **Multi-tenant models, provisioning** | **Phase 2 — Complete (verified on PostgreSQL)** |

### Multi-Tenant Models (Public Schema)

| Model | Status |
|---|---|
| `CourseCenter` (TenantMixin) | ✅ Declared |
| `CourseDomain` (DomainMixin) | ✅ Declared |
| `CenterPlan` | ✅ Declared |
| `CenterRegistration` | ✅ Declared |

### URL Scheme (Path-Based)

| Pattern | Schema | Purpose |
|---|---|---|
| `/` | public | Platform landing + center directory |
| `/register/`, `/register/verify/` | public | Center signup + email verification |
| `/centers/` | public | Center directory listing |
| `/c/{slug}/` | tenant | Center landing page with course listing |
| `/c/{slug}/courses/` | tenant | Full catalog |
| `/c/{slug}/courses/{course}/` | tenant | Course detail + enroll |
| `/c/{slug}/accounts/login/` | tenant | Student/instructor login |
| `/c/{slug}/admin/` | tenant | Center Wagtail admin |
| `/c/{slug}/dashboard/` | tenant | Instructor/student dashboard |

---

## 5. Verification Commands

### Frontend
```bash
cd platform/frontend
npm run check        # astro check — should be clean (0 errors)
npm run build        # requires backend for SSG fetches
```

### Backend
```bash
cd platform/backend
python manage.py check
python manage.py test apps.pages apps.learning
```

### Platform Gates (from plan §13)
```bash
# From platform/
! grep -rnoE '#[0-9a-fA-F]{3,6}' frontend/src/components  # Must return empty (no raw hex)
astro check                                           # Must pass
make backend-check                                    # Must pass
```

---

## 6. Cross-Reference: Skills to Use

| Skill | When |
|---|---|
| `.claude/skills/platform-theme-audit` | After any token/font/component change |
| `.claude/skills/component-structure-check` | Before/after adding or moving a component |
| `.agents/skills/design-system-tokens` | Defining token/variant layer |
| `.agents/skills/playwright-best-practices` | Writing admin/profile browser specs |
| `.agents/skills/website-screenshot` | Visual review of admin at 3 widths |
| `.agents/skills/use-case-triage` | Turning §11 use cases into ranked tickets |

---

## 7. Next Actions (Priority Order)

1. **Fix AGENTS.md paths** — Update all `Clients/platform/` → `platform/` references
2. **Complete Phase 2** — PostgreSQL schema-per-tenant split (backend)
3. **Install FlyonUI** — For admin workspace (`npm i -D flyonui@latest` in `platform/frontend`)
4. **Create `lib/variants.ts`** — Foundation for component variant contract (P0)
5. **Tokenize 63 hard-coded hex values** — Gate in CI (P0)
6. **Build 5-tab Profile** — `/profile/`, `/profile/subscription/`, `/profile/integrations/`, `/profile/security/`, `/profile/activity/` (P1)
7. **Build Admin Shell** — `/admin-app/` route group with FlyonUI (P2)

---

## 8. Key Files to Edit for Path Fixes

```bash
# Primary
platform/AGENTS.md

# Secondary (README references)
platform/README.md
platform/CHANGELOG.md

# Verify after fixes
cd platform && make check
cd platform && make backend-check
```
