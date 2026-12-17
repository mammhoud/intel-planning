# Custom Platforms — Theme Engine Architecture

> **Status:** Active · **Version:** 1.0 · **Location:** `assets/theme/engine/`

This document describes the reusable theme engine that supports multiple
applications (CRM, POS, LMS, Landing Pages, and future products) with
theme inheritance, overrides, dark mode, multi-brand support, and runtime
theme switching.

---

## Table of Contents

1. [Architecture Diagram](#1-architecture-diagram)
2. [Theme Structure](#2-theme-structure)
3. [Inheritance Strategy](#3-inheritance-strategy)
4. [Override Strategy](#4-override-strategy)
5. [Configuration Examples](#5-configuration-examples)

---

## 1. Architecture Diagram

```text
                         ┌──────────────────────────────────────────────┐
                         │              HTML Document Root             │
                         │                                            │
                         │   <html                                     │
                         │     data-theme="lms"      ←─ active theme   │
                         │     data-brand="structa"    ←─ brand override │
                         │     class="dark"           ←─ dark mode      │
                         │   >                                        │
                         └─────────────┬────────────────────────────┘
                                       │
                   CSS Cascade (last wins)
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         │                             │                             │
         ▼                             ▼                             ▼
  ┌──────────────┐           ┌──────────────────┐          ┌──────────────┐
  │  Layer 1     │           │  Layer 2          │          │  Layer 3     │
  │  Base Tokens │           │  Theme Tokens     │          │  Brand       │
  │              │           │                  │          │  Overrides   │
  │ op-default-* │           │ op-<theme>-*     │          │              │
  │ (always on)  │           │ (per data-theme) │          │ [data-brand] │
  └──────┬───────┘           └────────┬─────────┘          └──────┬───────┘
         │                            │                           │
         └────────────────────────────┼───────────────────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────────┐
                         │  Layer 4: Semantic Aliases  │
                         │  --op-token-*               │
                         │  (engine/_op-tokens.scss)   │
                         │                            │
                         │  Remaps theme tokens →     │
                         │  semantic names components  │
                         │  actually consume.         │
                         └─────────────┬──────────────┘
                                       │
                                       ▼
                         ┌──────────────────────────────┐
                         │  Layer 5: Dark Mode         │
                         │  .dark                      │
                         │  (overrides surface/ink     │
                         │   tokens per theme)         │
                         └─────────────┬──────────────┘
                                       │
                                       ▼
                         ┌──────────────────────────────┐
                         │  Layer 6: Components        │
                         │                            │
                         │  engine/components/        │
                         │  (consume --op-token-*)     │
                         │                            │
                         │  <theme>/components/        │
                         │  (consume --op-<theme>-*)   │
                         └──────────────────────────────┘
```

### Request lifecycle

```text
Browser loads CSS
  → :root sets op-default-* (base palette always present)
  → op-lms-*, op-crm-*, op-pos-* tokens defined (available, not active)
  → :root sets --op-token-* = op-default-* (semantic base mapping)
  → [data-theme="lms"] remaps --op-token-* → op-lms-*
  → [data-brand="structa"] overrides --op-token-primary
  → .dark overrides --op-token-neutral-* and op-*-paper/ink/card
  → Components render using --op-token-* (resolved values)
```

---

## 2. Theme Structure

### Directory layout

```text
assets/theme/
├── _index.scss                 # master: imports all themes + engine
├── engine/                     # theme engine (runtime layer)
│   ├── _index.scss             # engine entry point
│   ├── _op-tokens.scss         # semantic alias definitions (--op-token-*)
│   ├── _op-engine.scss         # [data-theme], .dark, [data-brand] overrides
│   └── components/             # theme-agnostic BEM components
│       ├── _op-form.scss       # forms (input, label, switch, check)
│       ├── _op-alert.scss      # alerts & toasts
│       ├── _op-nav.scss        # navigation & tabs
│       └── _op-table.scss      # data tables
├── default/                    # base theme (op-default-*)
│   ├── _index.scss
│   ├── tokens/
│   │   ├── _op-default-theme.scss
│   │   ├── variables/           # archived _variables.scss, _mixins.scss
│   │   ├── base/                # reset, typography, spacing, animations
│   │   ├── elements/            # archived element SCSS (card, button…)
│   │   ├── header/              # archived header SCSS
│   │   ├── footer/              # archived footer SCSS
│   │   └── template/            # archived page-template SCSS
│   ├── components/              # BEM component partials
│   ├── templates/               # HTML reference templates
│   └── design-systems/          # editorial, brutalist, glassmorphism
├── lms/                         # LMS theme (op-lms-*)
├── crm/                         # CRM theme (op-crm-*)
├── pos/                         # POS theme (op-pos-*)
├── DESIGN-SYSTEM.md             # design system specification
├── THEME-ENGINE.md              # this file
└── README.md                    # directory structure & import guide
```

### Token naming convention

| Layer | Pattern | Example |
|---|---|---|
| Raw (per-theme) | `--op-<theme>-<property>` | `--op-lms-primary` |
| Semantic alias | `--op-token-<property>` | `--op-token-primary` |
| Component class | `.op-<theme>-<block>` | `.op-lms-course-card` |
| Generic component | `.op-<block>` | `.op-form-input` |

### Three-layer token model

```text
Layer 1 (Raw):        --op-lms-primary: 233 76% 56%;
                      ↓ (defined in lms/tokens/_op-lms-theme.scss)

Layer 2 (Semantic):  --op-token-primary: hsl(var(--op-lms-primary));
                      ↓ (remapped in engine/_op-engine.scss via [data-theme])

Layer 3 (Component):  .op-btn { background: var(--op-token-primary); }
                      ↓ (consumes only semantic aliases)
```

This separation means:
- **Switching themes** changes Layer 2 only — no component CSS changes.
- **Adding a new theme** requires only a new token file + a `[data-theme]`
  block in `_op-engine.scss`. Zero component changes.
- **White-labeling** overrides Layer 2 brand colors via `[data-brand]`.

---

## 3. Inheritance Strategy

### CSS cascade order (last wins)

```text
1. :root                                    → op-default-* base tokens
2. :root                                    → --op-token-* = op-default-*
3. .dark (on :root)                         → op-default-* dark overrides
4. [data-theme="lms"]                       → op-lms-* token definitions
5. [data-theme="lms"]                       → --op-token-* remapped to op-lms-*
6. [data-theme="lms"].dark                  → op-lms-* dark overrides
7. [data-brand="structa"]                    → --op-token-primary override
8. Local scope (inline style / class)       → --op-token-* override (escape hatch)
```

### How inheritance works

1. **Base layer** (`default/tokens/_op-default-theme.scss`):
   Defines `--op-default-*` on `:root`. This is always loaded and always
   present. It is the fallback for every semantic alias.

2. **Theme layer** (e.g., `lms/tokens/_op-lms-theme.scss`):
   Defines `--op-lms-*` on `:root`. The custom properties exist in the
   cascade but are not consumed until the engine remaps the semantic
   aliases.

3. **Semantic layer** (`engine/_op-tokens.scss`):
   Defines `--op-token-*` on `:root`, initially mapping to
   `op-default-*`. This is what components consume.

4. **Engine remap** (`engine/_op-engine.scss`):
   When `[data-theme="lms"]` is set on `<html>`, a higher-specificity
   selector remaps `--op-token-*` to `op-lms-*`. Because attribute
   selectors `[data-theme]` have higher specificity than `:root` (which
   is equivalent to a type selector), the remap wins.

5. **Dark mode** (each theme's token file + engine):
   Each theme defines `.dark { --op-<theme>-paper: …; … }`. The engine
   also remaps `--op-token-neutral-*` under `.dark`. Because `.dark`
   is a class selector, it has higher specificity than `:root`, so dark
   overrides win.

6. **Brand overrides** (`engine/_op-engine.scss`):
   `[data-brand="…"]` selectors override only the brand color tokens
   (`--op-token-primary`, `--op-token-secondary`, `--op-token-accent`).
   These are placed after `[data-theme]` blocks so they win the cascade.

### Specificity chain

```text
:root                          → specificity 0-0-1 (element)
:root.dark                     → specificity 0-1-1 (class + element)
[data-theme="lms"]             → specificity 0-1-0 (attribute)
[data-theme="lms"].dark        → specificity 0-2-0 (attribute + class)
[data-brand="structa"]           → specificity 0-1-0 (attribute)
[data-theme="lms"][data-brand]  → specificity 0-2-0 (two attributes)
```

The cascade resolves correctly because:
- `[data-theme]` beats `:root` (attribute > element)
- `.dark` on `[data-theme]` beats `[data-theme]` alone
- `[data-brand]` is defined after `[data-theme]` in source order

---

## 4. Override Strategy

### Four override levels

| Level | Mechanism | Scope | Use case |
|---|---|---|---|
| 1. Theme | `[data-theme="…"]` | Entire app | Switch product theme (LMS→CRM) |
| 2. Brand | `[data-brand="…"]` | Entire app | White-label color customization |
| 3. Dark | `.dark` class | Entire app | Dark mode toggle |
| 4. Local | Inline `style` / scoped class | Single element/section | One-off customization |

### Theme override

Setting `data-theme` on `<html>` activates a theme. The engine remaps
all semantic tokens. No other markup changes needed.

```html
<!-- Default theme -->
<html data-theme="default">

<!-- LMS theme -->
<html data-theme="lms">

<!-- CRM theme -->
<html data-theme="crm">

<!-- POS theme -->
<html data-theme="pos">
```

### Brand override

Brand overrides recolor only the brand identity colors (primary,
secondary, accent). Spacing, radius, shadows, and motion remain from
the active theme.

```html
<!-- Custom Platforms brand (default) -->
<html data-theme="lms" data-brand="structa">

<!-- Custom Platforms brand -->
<html data-theme="lms" data-brand="structa">

<!-- Operit POS brand -->
<html data-theme="pos" data-brand="operit">

<!-- Operit brand -->
<html data-theme="crm" data-brand="operit">
```

### Dark mode override

Dark mode is toggled by adding/removing `.dark` on `<html>`. Each theme
defines its own dark surface overrides. The engine remaps the neutral
ramp automatically.

```html
<!-- Light mode (default) -->
<html data-theme="lms">

<!-- Dark mode -->
<html data-theme="lms" class="dark">
```

### Local override (escape hatch)

Any component or section can override a token via inline style or a
scoped CSS rule. The cascade ensures these win because they are more
specific than attribute selectors.

```html
<!-- Inline override -->
<div style="--op-token-primary: hsl(280 80% 50%)">
  <button class="op-btn">Custom-colored button</button>
</div>
```

```scss
/* Scoped class override */
.my-section {
  --op-token-primary: hsl(280 80% 50%);
  --op-token-radius-md: 1rem;
}
```

### Design-token override (adding a new theme)

To add a new theme (e.g., "medical"):

1. Create `theme/medical/tokens/_op-medical-theme.scss` with all
   `--op-medical-*` tokens.
2. Add a `[data-theme="medical"]` block in `engine/_op-engine.scss`
   remapping `--op-token-*` to `op-medical-*`.
3. Create component partials under `theme/medical/components/`.
4. Import the theme token file in the master `_index.scss`.

No changes to any existing component or the semantic alias layer are
needed.

---

## 5. Configuration Examples

### Example 1: Custom Platforms LMS (light mode)

```html
<!DOCTYPE html>
<html data-theme="lms" data-brand="structa" lang="en">
<head>
  <link rel="stylesheet" href="/static/css/theme.css">
</head>
<body>
  <header class="op-nav op-nav--sticky">
    <a class="op-nav__brand" href="/">
      <img src="/logo.svg" alt="Custom Platforms">
    </a>
    <ul class="op-nav__list">
      <li class="op-nav__item active"><a href="/courses">Courses</a></li>
      <li class="op-nav__item"><a href="/about">About</a></li>
    </ul>
  </header>
  <main>
    <div class="op-lms-course-card">
      <div class="op-lms-course-card__img">
        <img src="/course.jpg" alt="React Course">
      </div>
      <div class="op-lms-course-card__body">
        <h3 class="op-lms-course-card__title">React Front to Back</h3>
      </div>
    </div>
  </main>
</body>
</html>
```

### Example 2: Operit POS (dark mode)

```html
<!DOCTYPE html>
<html data-theme="pos" data-brand="operit" class="dark" lang="en">
<head>
  <link rel="stylesheet" href="/static/css/theme.css">
</head>
<body>
  <div class="op-pos-register">
    <div class="op-pos-register__cart">
      <div class="op-pos-register__cart-item">
        <div class="info">
          <div class="name">Espresso</div>
          <div class="price">$3.50</div>
        </div>
        <div class="qty">
          <button>−</button>
          <span class="count">2</span>
          <button>+</button>
        </div>
        <div class="line-total">$7.00</div>
      </div>
    </div>
    <div class="op-pos-register__totals">
      <div class="row grand">
        <span>Total</span>
        <span>$7.00</span>
      </div>
    </div>
    <div class="op-pos-register__checkout">
      <button class="checkout-btn">Charge $7.00</button>
    </div>
  </div>
</body>
</html>
```

### Example 3: Operit (command center)

```html
<!DOCTYPE html>
<html data-theme="crm" data-brand="operit" lang="en">
<head>
  <link rel="stylesheet" href="/static/css/theme.css">
</head>
<body>
  <div class="op-crm-command">
    <div class="op-crm-command__topbar">
      <input class="search" type="search" placeholder="Search contacts…">
    </div>
    <aside class="op-crm-command__sidebar">
      <nav>
        <div class="op-crm-command__nav-section">Pipeline</div>
        <a href="/leads" class="active">Leads</a>
        <a href="/deals">Deals</a>
      </nav>
    </aside>
    <main class="op-crm-command__main">
      <div class="op-crm-command__grid">
        <div class="op-crm-command__stat">
          <div class="label">Total Revenue</div>
          <div class="value">$48.2k</div>
          <div class="delta delta--up">↑ 12.5%</div>
        </div>
      </div>
      <div class="op-crm-pipeline">
        <div class="op-crm-pipeline__column op-crm-pipeline__column--lead">
          <div class="op-crm-pipeline__column-header">
            <span class="op-crm-pipeline__column-title">Lead</span>
            <span class="op-crm-pipeline__column-count">8</span>
          </div>
          <div class="op-crm-pipeline__column-body">
            <div class="op-crm-pipeline__card">
              <div class="op-crm-pipeline__card-title">Acme Corp</div>
              <div class="op-crm-pipeline__card-meta">
                <span>John Doe</span>
                <span class="value">$12k</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</body>
</html>
```

### Example 4: Runtime theme switching (JavaScript)

```javascript
// Switch from LMS to CRM theme at runtime
document.documentElement.setAttribute('data-theme', 'crm');

// Toggle dark mode
document.documentElement.classList.toggle('dark');

// Switch brand (white-label)
document.documentElement.setAttribute('data-brand', 'operit');

// Smooth transition (opt-in)
document.documentElement.classList.add('op-theme-transition');
// …switch theme…
// Remove after transition if desired:
// document.documentElement.classList.remove('op-theme-transition');
```

### Example 5: Adding a custom brand at runtime

```javascript
// Define a custom brand inline (no pre-defined [data-brand] needed)
const root = document.documentElement;
root.style.setProperty('--op-token-primary', 'hsl(280 80% 50%)');
root.style.setProperty('--op-token-secondary', 'hsl(320 70% 55%)');
root.style.setProperty('--op-token-accent', 'hsl(180 60% 50%)');
// Every component instantly restyles.
```

### Example 6: Product SCSS entry point

```scss
// Clients/custom-platform/assets/styles/_index.scss

// 1. Import the base theme (always needed)
@import 'theme/default';

// 2. Import the product theme
@import 'theme/lms';

// 3. Import the engine (semantic aliases + runtime switching)
@import 'theme/engine';

// 4. Import product-specific component overrides
@import 'pages/home';
@import 'pages/about';
```

### Example 7: Full master import (all themes)

```scss
// assets/theme/_index.scss

@import 'default';   // base palette + all components + archived SCSS
@import 'lms';        // LMS tokens + components
@import 'crm';        // CRM tokens + components
@import 'pos';        // POS tokens + components
@import 'engine';     // semantic aliases + runtime switching + generic components
```

---

## Runtime switching summary

| Action | HTML change | CSS effect |
|---|---|---|
| Switch theme | `data-theme="crm"` | All `--op-token-*` remap to `op-crm-*` |
| Switch brand | `data-brand="operit"` | `--op-token-primary/secondary/accent` override |
| Dark mode on | `class="dark"` | Surface/ink tokens invert per theme |
| Dark mode off | remove `dark` class | Surface/ink tokens revert to light |
| Smooth switch | `class="op-theme-transition"` | Color properties animate over 200ms |
| Reduced motion | `prefers-reduced-motion: reduce` | All transitions → 0.01ms |

All switches are **instant** (CSS custom property re-resolution) unless
`.op-theme-transition` is present, in which case color properties
animate smoothly. No JavaScript layout recalculation is needed — the
browser re-resolves `var()` references when custom properties change.
