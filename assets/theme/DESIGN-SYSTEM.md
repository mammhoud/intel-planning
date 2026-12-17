# Custom Platforms — Unified Design System Specification

> **Status:** Active · **Version:** 1.0 · **Location:** `assets/theme/`

This document defines the unified design system shared across all Custom Platforms products (CRM, POS, LMS, Landing Pages, and future products). It is
the single source of truth for design tokens, component standards, and
accessibility recommendations.

---

## Table of Contents

1. [Colors](#1-colors)
2. [Typography](#2-typography)
3. [Spacing](#3-spacing)
4. [Components](#4-components)
5. [Deliverables](#5-deliverables)
   - [Design Tokens](#design-tokens)
   - [Theme Variables](#theme-variables)
   - [Component Standards](#component-standards)
   - [Accessibility Recommendations](#accessibility-recommendations)
   - [Documentation](#documentation)

---

## 1. Colors

### Color categories

Every product exposes seven color categories. Each is tokenised as a
CSS custom property with the `--op-<theme>-<category>` pattern, and
abstracted behind a semantic alias `--op-token-<category>`.

| Category | Semantic alias | Purpose |
|---|---|---|
| Primary | `--op-token-primary` | Brand identity, CTAs, active states |
| Secondary | `--op-token-secondary` | Supporting accent, gradients |
| Accent | `--op-token-accent` | Tertiary highlight, badges |
| Success | `--op-token-success` | Positive states, confirmations |
| Warning | `--op-token-warning` | Caution, pending states |
| Error | `--op-token-error` | Destructive actions, validation errors |
| Neutral | `--op-token-neutral-0..9` | Surfaces, text, borders |

### Color values per theme

All colors use **HSL channel notation** (`H S% L%`) so they can be
assembled with `hsl(var(--…))` and adjusted with opacity via
`hsl(var(--…) / 0.3)`.

| Token | Default | LMS | CRM | POS |
|---|---|---|---|---|
| Primary | `217 91% 43%` | `233 76% 56%` | `200 89% 44%` | `165 50% 32%` |
| Secondary | `265 75% 65%` | `265 75% 65%` | `175 70% 38%` | `35 80% 50%` |
| Accent | `48 100% 50%` | `48 96% 56%` | `48 96% 56%` | `48 96% 53%` |
| Success | `144 68% 37%` | `144 68% 37%` | `144 68% 37%` | `144 68% 37%` |
| Warning | `38 92% 50%` | `38 92% 50%` | `38 92% 50%` | `38 92% 50%` |
| Error | `0 72% 51%` | `0 72% 51%` | `0 72% 51%` | `0 72% 51%` |

### Neutral ramp

| Alias | Light | Dark | Role |
|---|---|---|---|
| `--op-token-neutral-0` | Card (white) | Card (dark surface) | Highest surface |
| `--op-token-neutral-1` | Paper (off-white) | Paper (near-black) | Page background |
| `--op-token-neutral-3` | Line (light gray) | Line (dark gray) | Borders, dividers |
| `--op-token-neutral-5` | Muted @ 50% | Muted @ 50% | Disabled, placeholders |
| `--op-token-neutral-7` | Muted | Muted | Secondary text |
| `--op-token-neutral-9` | Ink (near-black) | Ink (near-white) | Primary text |

### Dark mode

Dark mode is activated by adding the `.dark` class to `<html>`. Each
theme defines its own dark overrides for surface/ink tokens. The engine
remaps the neutral ramp automatically. See [Theme Engine](THEME-ENGINE.md).

---

## 2. Typography

### Font families

| Alias | Default | LMS | CRM | POS |
|---|---|---|---|---|
| `--op-token-font-sans` | Inter | Inter | Inter | Outfit |
| `--op-token-font-mono` | JetBrains Mono | JetBrains Mono | JetBrains Mono | JetBrains Mono |
| `--op-token-font-display` | Inter | Inter | Inter | Outfit |

LMS additionally defines `--op-lms-font-serif` (Source Serif Pro) for
editorial/body copy.

### Font sizes (modular scale — 1.250 Major Third)

| Alias | Size | Pixels | Usage |
|---|---|---|---|
| `--op-token-text-xs` | 0.75rem | 12px | Captions, meta, badges |
| `--op-token-text-sm` | 0.875rem | 14px | Body text (compact) |
| `--op-token-text-base` | 1rem | 16px | Body text (default) |
| `--op-token-text-lg` | 1.125rem | 18px | Lead paragraphs |
| `--op-token-text-xl` | 1.25rem | 20px | Subheadings |
| `--op-token-text-2xl` | 1.5rem | 24px | Section headings |
| `--op-token-text-3xl` | 1.875rem | 30px | Page headings |
| `--op-token-text-4xl` | 2.25rem | 36px | Hero headings |
| `--op-token-text-5xl` | 3rem | 48px | Display headings |
| `--op-token-text-6xl` | 3.75rem | 60px | Mega display |

### Font weights

| Alias | Value | Usage |
|---|---|---|
| `--op-token-weight-light` | 300 | Large display text |
| `--op-token-weight-regular` | 400 | Body text |
| `--op-token-weight-medium` | 500 | Buttons, labels |
| `--op-token-weight-semibold` | 600 | Subheadings, active nav |
| `--op-token-weight-bold` | 700 | Headings, titles |
| `--op-token-weight-extrabold` | 800 | Stat values, prices |
| `--op-token-weight-black` | 900 | Brutalist display |

### Line heights

| Alias | Value | Usage |
|---|---|---|
| `--op-token-leading-none` | 1 | Stat values, KPIs |
| `--op-token-leading-tight` | 1.25 | Headings |
| `--op-token-leading-snug` | 1.375 | Subheadings |
| `--op-token-leading-normal` | 1.5 | UI text, form labels |
| `--op-token-leading-relaxed` | 1.625 | Body copy |
| `--op-token-leading-loose` | 2 | Wide editorial |

### Letter spacing

| Alias | Value | Usage |
|---|---|---|
| `--op-token-tracking-tighter` | -0.05em | Large display |
| `--op-token-tracking-tight` | -0.025em | Headings |
| `--op-token-tracking-normal` | 0 | Body text |
| `--op-token-tracking-wide` | 0.025em | Buttons |
| `--op-token-tracking-wider` | 0.05em | Labels |
| `--op-token-tracking-widest` | 0.1em | Uppercase eyebrows |

---

## 3. Spacing

### Margin / padding scale

The spacing scale is shared across all themes, but each theme can
override individual steps (e.g., LMS uses wider spacing for reading
comfort, CRM uses tighter spacing for data density).

| Alias | Default | LMS | CRM | POS |
|---|---|---|---|---|
| `--op-token-space-0` | 0 | 0 | 0 | 0 |
| `--op-token-space-px` | 1px | 1px | 1px | 1px |
| `--op-token-space-xs` | 0.25rem | 0.375rem | 0.25rem | 0.25rem |
| `--op-token-space-sm` | 0.5rem | 0.625rem | 0.5rem | 0.5rem |
| `--op-token-space-md` | 1rem | 1.25rem | 0.875rem | 0.75rem |
| `--op-token-space-lg` | 1.5rem | 1.75rem | 1.25rem | 1rem |
| `--op-token-space-xl` | 2rem | 2.5rem | 1.75rem | 1.5rem |
| `--op-token-space-2xl` | 3rem | 3.5rem | 2.5rem | 2rem |
| `--op-token-space-3xl` | 4rem | 5rem | 3.5rem | 3rem |

### Section padding

| Alias | Default | LMS | CRM | POS |
|---|---|---|---|---|
| `--op-token-section-lg` | 5rem | 6rem | 4rem | 3.5rem |
| `--op-token-section-xl` | 6rem | 8rem | 5rem | 5rem |

### Grid system

| Token | Value | Description |
|---|---|---|
| `--op-token-grid-columns` | 12 | Column count |
| `--op-token-grid-gutter` | `--op-token-space-md` | Default gutter |
| `--op-token-grid-gutter-sm` | `--op-token-space-sm` | Tight gutter |
| `--op-token-grid-gutter-lg` | `--op-token-space-lg` | Wide gutter |
| `--op-token-grid-max-width` | 80rem | Max content width |

### Container widths

| Alias | Width | Breakpoint |
|---|---|---|
| `--op-token-container-sm` | 40rem (640px) | `sm` |
| `--op-token-container-md` | 48rem (768px) | `md` |
| `--op-token-container-lg` | 64rem (1024px) | `lg` |
| `--op-token-container-xl` | 80rem (1280px) | `xl` |
| `--op-token-container-2xl` | 96rem (1536px) | `2xl` |

### Breakpoints

| Alias | Width |
|---|---|
| `--op-token-bp-sm` | 640px |
| `--op-token-bp-md` | 768px |
| `--op-token-bp-lg` | 1024px |
| `--op-token-bp-xl` | 1280px |
| `--op-token-bp-2xl` | 1536px |

---

## 4. Components

All components follow **BEM** (Block Element Modifier) naming. Theme-
specific components use the `op-<theme>-<block>` prefix. Theme-agnostic
components (in `engine/components/`) use `op-<block>` and consume
`--op-token-*` semantic aliases.

### Buttons

**Files:** `default/components/_op-btn.scss`, per-theme variants

| Variant | Class | Description |
|---|---|---|
| Primary | `.op-btn` | Solid primary background |
| Secondary | `.op-btn--secondary` | Secondary color |
| Outline | `.op-btn--outline` | Bordered, transparent bg |
| Ghost | `.op-btn--ghost` | No bg, hover tint |
| Gradient | `.op-btn--gradient` | Animated gradient |
| Link | `.op-btn--link` | Inline text link with underline |
| Round/Icon | `.op-btn--round` | Circular icon button |

**Sizes:** `--xs`, `--sm`, `--md`, `--lg`, `--xl`, `--block`

**States:** default, `:hover`, `:focus-visible`, `:active`, `:disabled`

### Forms

**File:** `engine/components/_op-form.scss`

| Element | Class | Description |
|---|---|---|
| Text input | `.op-form-input` | Standard text input |
| Textarea | `.op-form-textarea` | Multi-line input |
| Select | `.op-form-select` | Dropdown select |
| Label | `.op-form-label` | Field label with required marker |
| Help text | `.op-form-help` | Field description |
| Error text | `.op-form-error-text` | Validation error |
| Checkbox/Radio | `.op-form-check` | Inline check control |
| Switch | `.op-form-switch` | Toggle switch |
| Field group | `.op-form-group` | Label + input + help wrapper |
| Field row | `.op-form-row` | Inline field layout |

**Validation states:** `.is-invalid` (red border + error shadow),
`.is-valid` (green border)

### Cards

**Files:** `default/components/_op-card.scss`, per-theme variants

| Variant | Class | Description |
|---|---|---|
| Default | `.op-card` | Standard surface with shadow |
| Minimal | `.op-card--minimal` | Larger padding, elevated shadow |
| List | `.op-card--list` | Horizontal image-left layout |
| Interactive | `.op-card--interactive` | Hover lift + cursor |
| Gradient | `.op-card--gradient` | Dark inverted surface |
| Padded | `.op-card--padded` | Reduced padding |
| Compact | `.op-card--compact` | Dense layout |

### Tables

**Files:** `engine/components/_op-table.scss`, `crm/components/tables/_op-crm-table.scss`

| Feature | Class | Description |
|---|---|---|
| Responsive wrapper | `.op-table-wrapper` | Horizontal scroll on overflow |
| Base table | `.op-table` | Semantic HTML table |
| Striped | `.op-table--striped` | Alternating row backgrounds |
| Bordered | `.op-table--bordered` | Cell borders |
| Compact | `.op-table--compact` | Reduced padding |
| Hover rows | `.op-table--hover` | Row highlight on hover |
| Numeric cell | `.op-table__cell--numeric` | Right-aligned, tabular nums |
| Mono cell | `.op-table__cell--mono` | Monospace font |
| Truncate cell | `.op-table__cell--truncate` | Ellipsis overflow |
| Actions cell | `.op-table__cell--actions` | Inline action buttons |

### Navigation

**File:** `engine/components/_op-nav.scss`

| Element | Class | Description |
|---|---|---|
| Nav bar | `.op-nav` | Horizontal navigation bar |
| Brand/logo | `.op-nav__brand` | Logo + name |
| Nav list | `.op-nav__list` | Horizontal link list |
| Nav item | `.op-nav__item` | Individual link |
| Actions | `.op-nav__actions` | Right-aligned actions |
| Mobile toggle | `.op-nav__toggle` | Hamburger (≤768px) |
| Sticky | `.op-nav--sticky` | Sticky positioning |
| Transparent | `.op-nav--transparent` | Over-hero transparent |
| Tabs | `.op-nav-tabs` | Tab navigation |
| Tab item | `.op-nav-tabs__item` | Individual tab |
| Pills variant | `.op-nav-tabs--pills` | Pill-style tabs |

### Modals

**File:** `default/components/_op-modal.scss`

| Element | Class | Description |
|---|---|---|
| Container | `.op-modal` | Fixed overlay (`.open` to show) |
| Backdrop | `.op-modal__backdrop` | Semi-transparent blur layer |
| Dialog | `.op-modal__dialog` | Centered card |
| Header | `.op-modal__header` | Title + close button |
| Close | `.op-modal__close` | Close button |
| Body | `.op-modal__body` | Content area |
| Footer | `.op-modal__footer` | Action buttons |

**Sizes:** `--sm` (24rem), default (32rem), `--lg` (48rem), `--xl`
(64rem), `--fullscreen` (100%)

### Alerts

**File:** `engine/components/_op-alert.scss`

| Variant | Class | Description |
|---|---|---|
| Info | `.op-alert--info` | Blue informational |
| Success | `.op-alert--success` | Green confirmation |
| Warning | `.op-alert--warning` | Amber caution |
| Error | `.op-alert--error` | Red error |
| Solid | `.op-alert--solid` | Strong filled background |
| Toast | `.op-alert--toast` | Fixed bottom-right notification |

**Elements:** `__icon`, `__title`, `__body`, `__close`

---

## 5. Deliverables

### Design Tokens

All design tokens are CSS custom properties defined in SCSS partials:

```text
assets/theme/
├── default/tokens/_op-default-theme.scss   # base palette
├── lms/tokens/_op-lms-theme.scss           # LMS palette
├── crm/tokens/_op-crm-theme.scss           # CRM palette
├── pos/tokens/_op-pos-theme.scss           # POS palette
└── engine/_op-tokens.scss                  # semantic aliases
```

Tokens follow three layers:
1. **Raw** — `--op-<theme>-<property>` (e.g., `--op-lms-primary`)
2. **Semantic** — `--op-token-<property>` (e.g., `--op-token-primary`)
3. **Component** — components reference `--op-token-*` only

### Theme Variables

Each theme defines a complete set of variables covering: colors,
typography, spacing, radius, shadows, transitions, z-index, and
theme-specific extras (e.g., CRM pipeline stage colors, POS touch
target sizing). See [Theme Engine Architecture](THEME-ENGINE.md) for
the full inheritance and override strategy.

### Component Standards

Every component is documented with:
- **BEM class name** and file location
- **Element** and **modifier** tables
- **State** variants (`:hover`, `:focus-visible`, `:disabled`)
- **Size** variants where applicable

Component SCSS files are at:
- `engine/components/` — theme-agnostic (consume `--op-token-*`)
- `<theme>/components/` — theme-specific (consume `--op-<theme>-*`)

### Accessibility Recommendations

#### Color contrast

| Combination | Light mode | Dark mode | Standard |
|---|---|---|---|
| Ink on Paper | 15:1 | 13:1 | AAA |
| Muted on Paper | 4.6:1 | 4.8:1 | AA |
| Primary on Card | 4.5:1 | 4.6:1 | AA |
| Error on Card | 4.5:1 | 4.5:1 | AA |
| Card on Line | — | — | Decorative only |

- **Minimum contrast:** 4.5:1 for body text (WCAG AA).
- **Large text** (≥18px or ≥14px bold): 3:1 minimum.
- **Interactive elements:** 3:1 against adjacent background.
- Never rely on color alone — always include an icon or text label
  for semantic states (success/warning/error).

#### Focus management

- All interactive elements use `:focus-visible` with a 2px outline
  in `--op-token-primary` at 2px offset.
- Modals trap focus within the dialog when open.
- Focus returns to the triggering element when a modal closes.
- Tab order follows visual order (DOM source order).

#### Touch targets

- POS theme enforces `--op-pos-touch-min: 2.75rem` (44px) minimum
  for all interactive elements, meeting WCAG 2.5.5 (Level AAA).
- Other themes use 2.5rem (40px) as the practical minimum.

#### Motion

- `prefers-reduced-motion: reduce` is respected globally — all
  transitions and animations are reduced to 0.01ms.
- Theme switching transitions are opt-in via `.op-theme-transition`
  on `<html>` to avoid affecting initial paint.

#### Screen readers

- Form inputs use `<label>` with `for` attribute (or wrapping `<label>`).
- Validation errors use `aria-describedby` pointing to the error text.
- Modals use `role="dialog"` and `aria-modal="true"`.
- Alert/toast elements use `role="alert"` or `role="status"`.
- Icon-only buttons have `aria-label`.

### Documentation

- **[DESIGN-SYSTEM.md](DESIGN-SYSTEM.md)** — this file (design spec)
- **[THEME-ENGINE.md](THEME-ENGINE.md)** — architecture and runtime
- **[README.md](README.md)** — directory structure and import guide
- **Inline SCSS headers** — every partial has a header block
  explaining its purpose, source, and token dependencies
