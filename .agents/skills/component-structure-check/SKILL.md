---
name: component-structure-check
description: Audit Clients/platform's Astro component layers and file placement — layouts/ vs components/layout vs components/ui vs components/blocks vs lib/types — and fail on layer inversions. Use before/after moving components, adding pages, or when asked to check the structure is correct and separated.
---

# Component structure check (Astro layers)

The platform separates four layers. Dependencies point **down only**:

```
pages/            route entry points — compose Layout + blocks
  layouts/        1 document shell (Layout.astro) — head, theme init, Header/Footer
    components/layout/   chrome only (Header.astro, Footer.astro)
      components/blocks/ content sections (Hero, CTA, Pricing, FAQ, …)
        components/ui/   primitives (Card, Badge, Button, Modal, PricingCard)
          types/ lib/    shapes and data access
```

Allowed: a block imports `ui/`; a `ui/` primitive imports `types/` and `lib/`.
Forbidden: `ui/` → `blocks/`, `blocks/` → `layouts/`, a page importing
`components/layout` directly, a primitive importing a route.

## Steps

```bash
cd Clients/platform/frontend/src

# 1. Layer inversions
grep -rl "components/blocks" components/ui          # must be empty
grep -rl "@/layouts/Layout\|components/layout" components/blocks   # must be empty
grep -rl "components/layout" pages                  # must be empty

# 2. Inventory (record the numbers; they are the baseline)
ls layouts | wc -l; ls components/layout; ls components/ui | wc -l; ls components/blocks | wc -l

# 3. Shared shapes must not live in a section
grep -rn "export interface\|export type" components/blocks/*.astro | head

# 4. Pages must not re-implement chrome
grep -rl "<header\|<footer" pages | head
```

## Rules to enforce

1. A shape both a section and a primitive need belongs in `src/types/`; the
   section re-exports it so existing importers keep resolving.
2. `Layout.astro` is the only place that renders `Header`/`Footer`, theme init,
   SEO, and the SSR data bridge.
3. A `blocks/` component renders one StreamField section and accepts its data as
   props; it never fetches. Fetching belongs in the page or `lib/api.ts`.
4. `ui/` components are reusable without knowing any page.
5. Files that render a whole page section belong in `blocks/`, not `ui/`.

## Finish with

`bun node_modules/astro/astro.js check` (0 errors) **and** one sentence per
violation found, either fixed or recorded with a reason.
