# Custom Platforms — Shared Theme Library

`assets/theme/` is the shared, product-agnostic theme library for
every Custom Platforms frontend. It contains tokenized design systems, BEM SCSS
component partials, and HTML reference templates organised by product
domain (`default`, `lms`, `crm`, `pos`).

## Directory structure

```text
assets/theme/
├── _index.scss               # master import (imports all four themes)
├── README.md                 # this file
├── default/                  # canonical base theme (op-default-*)
│   ├── _index.scss
│   ├── tokens/               # op-default-* custom properties
│   │   ├── _op-default-theme.scss
│   │   ├── variables/        # archived _variables.scss + _mixins.scss
│   │   ├── base/             # reset, typography, spacing, animations…
│   │   ├── elements/         # archived element SCSS (card, button, badge…)
│   │   ├── header/           # archived header SCSS (mega-menu, nav…)
│   │   ├── footer/           # archived footer SCSS
│   │   └── template/         # archived page-template SCSS
│   ├── components/           # BEM SCSS partials (op-card, op-btn…)
│   │   ├── cards/            # Card, CourseCard, PricingCard, QuizCard…
│   │   ├── headers/          # Header, HeaderHomeTechnology, MegaMenu
│   │   ├── footers/          # Footer, FooterHomeTechnology, FooterMainDemo
│   │   ├── navigation/       # Breadcrumb
│   │   ├── content/          # content components
│   │   ├── interactive/      # Scripts, back-to-top
│   │   ├── _op-card.scss
│   │   ├── _op-btn.scss
│   │   ├── _op-badge.scss
│   │   ├── _op-breadcrumb.scss
│   │   ├── _op-accordion.scss
│   │   ├── _op-team.scss
│   │   ├── _op-testimonial.scss
│   │   ├── _op-counter.scss
│   │   ├── _op-pricing.scss
│   │   ├── _op-header.scss
│   │   ├── _op-footer.scss
│   │   ├── _op-megamenu.scss
│   │   ├── _op-pagination.scss
│   │   ├── _op-social.scss
│   │   ├── _op-section-title.scss
│   │   ├── _op-progressbar.scss
│   │   └── _op-modal.scss
│   ├── templates/            # full HTML page templates (reference only)
│   │   ├── pages/            # main-demo, about, contact, pricing, 404…
│   │   ├── blog/             # blog grid, list, details, post formats
│   │   ├── shop/             # shop grid, single product
│   │   ├── course/           # course details, lessons, quizzes
│   │   ├── instructor/       # instructor dashboard, profile, courses
│   │   ├── student/          # student dashboard, profile, wishlist
│   │   ├── event/            # event grid, list, details
│   │   ├── elements/         # newsletter, counterup
│   │   └── fragments/        # project-copied partials (header, footer, hero, cta)
│   └── design-systems/       # higher-order design variations
│       ├── _op-default-editorial.scss
│       ├── _op-default-brutalist.scss
│       └── _op-default-glassmorphism.scss
├── lms/                      # LMS / educational theme (op-lms-*)
│   ├── _index.scss
│   ├── tokens/_op-lms-theme.scss
│   ├── components/
│   │   ├── cards/             # course-card, instructor-card, quiz-card
│   │   ├── layout/            # header, sidebar
│   │   ├── content/
│   │   ├── navigation/
│   │   ├── course/
│   │   └── dashboard/
│   ├── templates/            # project-copied learning templates
│   │   ├── course/           # course_detail, lesson, catalog
│   │   ├── dashboard/        # dashboard, profile
│   │   └── fragments/        # course_list, lesson_progress, header, footer
│   └── design-systems/
│       └── _op-lms-bento.scss
├── crm/                      # CRM / data-dense theme (op-crm-*)
│   ├── _index.scss
│   ├── tokens/_op-crm-theme.scss
│   ├── components/
│   │   ├── tables/           # data table with row/column BEM
│   │   ├── pipeline/         # kanban pipeline with stage colors
│   │   ├── cards/            # contact card
│   │   ├── navigation/
│   │   ├── layout/
│   │   └── dashboard/
│   ├── templates/             # project-copied CRM pages
│   │   ├── pages/            # contact, about, pricing, faq
│   │   └── fragments/        # list, pagination, form, stat-card
│   └── design-systems/
│       └── _op-crm-command.scss
├── pos/                      # POS / register theme (op-pos-*)
│   ├── _index.scss
│   ├── tokens/_op-pos-theme.scss
│   ├── components/
│   │   ├── products/         # product card (touch-friendly)
│   │   ├── receipt/          # monospace receipt
│   │   ├── register/         # checkout panel (cart + totals + keypad)
│   │   ├── kpi/              # KPI stat tiles
│   │   ├── navigation/
│   │   └── dashboard/
│   ├── templates/            # project-copied POS templates
│   │   ├── dashboard/        # admin dashboard
│   │   ├── admin/            # products, users, settings, devices
│   │   └── fragments/        # tables, invoice
│   └── design-systems/
│       └── _op-pos-double-bezel.scss
├── saas/                     # Modern SaaS variation (op-saas-*)
│   └── tokens/_op-saas-theme.scss
├── enterprise/               # Enterprise variation (op-enterprise-*)
│   └── tokens/_op-enterprise-theme.scss
├── corporate/                # Corporate variation (op-corporate-*)
│   └── tokens/_op-corporate-theme.scss
├── educational/              # Educational variation (op-educational-*)
│   └── tokens/_op-educational-theme.scss
├── retail/                   # Retail variation (op-retail-*)
│   └── tokens/_op-retail-theme.scss
├── minimal/                  # Minimal variation (op-minimal-*)
│   └── tokens/_op-minimal-theme.scss
├── dark/                     # Dark-first variation (op-dark-*)
│   └── tokens/_op-dark-theme.scss
├── contrast/                 # High-contrast variation (op-contrast-*)
│   └── tokens/_op-contrast-theme.scss
├── kanakku/                  # Operit billing-admin variation (op-kanakku-*) — planned skeleton
│   ├── _index.scss
│   ├── tokens/               # _op-kanakku-theme.scss (values pending re-measure) + breakpoint map/mixins
│   ├── components/           # app shell partial
│   └── templates/            # authored reference pages (clone order documented)
├── operit-kanakku/          # Operit POS Kanakku admin clone (Bootstrap-overlay page scaffold)
│   ├── README.md             # clone integration notes
│   ├── html/                 # cloned admin page templates
│   └── assets/               # clone CSS/JS (css/, js/, img/, fonts/, plugins/, vendor/)
├── THEME-VARIATIONS.md       # variation specs (palettes, type, previews)
└── preview.html              # interactive theme switcher showcase
```

## Tokenisation convention

Every theme exposes its tokens with a `op-<theme-name>-*` prefix:

| Theme | Token prefix | Example |
|---|---|---|
| Default | `op-default-*` | `--op-default-primary: 217 91% 43%;` |
| LMS | `op-lms-*` | `--op-lms-primary: 233 76% 56%;` |
| CRM | `op-crm-*` | `--op-crm-primary: 200 89% 44%;` |
| POS | `op-pos-*` | `--op-pos-primary: 165 50% 32%;` |

Tokens use **HSL channel notation** (`H S% L%`) so they can be assembled
with `hsl(var(--op-*-primary))` or `hsl(var(--op-*-primary) / 0.3)` for
opacity. This matches the existing fusion `--op-*` convention.

## BEM naming convention

BEM blocks follow `op-<theme-name>-<block>`:

```scss
.op-lms-course-card { … }
.op-lms-course-card__title { … }
.op-lms-course-card--list { … }

.op-crm-table { … }
.op-crm-table__cell--status { … }
.op-crm-table--striped { … }

.op-pos-product-card { … }
.op-pos-product-card__add { … }
.op-pos-product-card--compact { … }
```

## Design system variations

Each theme can include one or more **design system** partials that override
tokens and add higher-order layout patterns:

| Theme | Design system | Character |
|---|---|---|
| default | Editorial | Wide serif typography, dropcaps, pullquotes |
| default | Industrial Brutalist | Zero radius, mechanical type, hazard red |
| default | Glassmorphism | Frosted blur surfaces, floating depth |
| lms | Bento Grid | Asymmetric 12-col dashboard grid |
| crm | Command Center | 3-pane telemetry shell |
| pos | Double-Bezel | Premium nested card (outer shell + inner core) |

## Theme variations

The library ships 8 token-only theme variations that share all components
and the semantic `--op-token-*` layer. Each is activated with a single
`data-theme` attribute and requires no component changes:

| Variation | `data-theme` | Character |
|---|---|---|
| Modern SaaS | `saas` | Indigo-violet, soft gradients, generous radius |
| Enterprise | `enterprise` | Deep blue, structured, conservative |
| Corporate | `corporate` | Navy-steel, serif display, flat |
| Educational | `educational` | Warm blue-green, rounded, friendly |
| Retail | `retail` | Coral-orange, bold, high-energy |
| Minimal | `minimal` | Monochrome, hairline, editorial |
| Dark | `dark` | Electric violet, dark-first, glow |
| High Contrast | `contrast` | Max luminance, thick borders, WCAG AAA |

See [THEME-VARIATIONS.md](THEME-VARIATIONS.md) for full specs (color
palettes, typography systems, preview examples) and open
[preview.html](preview.html) in a browser to switch between all 8
variations live.

## Staged variation — `kanakku` (Operit)

`kanakku/` is a product-scoped variation (invoice/billing
admin DNA for Operit) staged as a skeleton: a token partial, a 16-step
breakpoint map with `up()` / `down()` / `between()` / container-query mixins, and
the app-shell partial. Its token values currently mirror the CRM variation and are
listed as pending re-measure.

It is **not yet** in the master [`_index.scss`](_index.scss) import and has no
`[data-theme="kanakku"]` block in the engine — both land with its activation step
(see `POS/docs/plans/operit/theme-and-responsive-ui-plan.md` — POS submodule, branch `v1` — T3).

## Page clone — `operit-kanakku` (Operit POS)

`operit-kanakku/` is the **Operit POS** clone of the
Kanakku admin template — HTML page templates plus a Bootstrap-overlay CSS/JS scaffold,
moved here from `POS/operit-dev/theme/kanakku/`. It is a product-scoped
variation in its own directory (the `{product-prefix}-{design-dna}` id in
[`docs/plans/django-fusion/THEME_DIRECTORY_STRATEGY.md`](../../docs/plans/django-fusion/THEME_DIRECTORY_STRATEGY.md)),
separate from the token-only Operit `kanakku/` variation above. It ships no
`_index.scss` and is **not** imported by the theme engine.

## Importing a theme

In a product's SCSS entry point:

```scss
/* Import only the themes this product needs */
@import 'theme/default';
@import 'theme/lms';

/* Or import everything */
@import 'theme';
```

The path assumes `assets/` is in the SCSS `includePath` (which it is
for every Django-fusion and Astro product in the monorepo).

## Archived source

The `default/` theme's `tokens/` directory contains the original archived SCSS
from `.archives/theme/theme/` — `variables/`, `base/`, `elements/`, `header/`,
`footer/`, and `template/`. These are the raw source partials and are imported
by `default/_index.scss` alongside the newly-authored BEM component partials
in `components/`. This preserves the original design while layering clean BEM
components on top.

## CSS → SCSS

All stylesheets are `.scss` partials (prefixed with `_`). The archived
`style.scss` is at `default/tokens/_style.scss`. No plain `.css` files remain
in the theme library — everything compiles through the SCSS pipeline.
