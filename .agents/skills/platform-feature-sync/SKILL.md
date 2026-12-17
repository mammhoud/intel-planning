---
name: platform-feature-sync
description: Port a page, component or feature from Clients/structa.cloud into Clients/platform without shipping calls to APIs the platform backend does not serve. Use when told to bring platform up to date, add a missed feature, or copy a surface between the two trees.
---

# Feature sync: structa.cloud → platform

The two trees share history but not backends. Copying a page verbatim is how a
tree ends up fetching `/apis/events/` on a backend that has no events app.

## Preflight (do this before copying anything)

1. **What does the surface call?**
   ```bash
   cd Clients/structa.cloud/frontend/src
   grep -nE "'/apis/[a-z/-]+|'/api/[a-z/-]+|'/fragment/" pages/<route>.astro lib/<helper>.ts
   ```
2. **Does platform serve it?**
   ```bash
   grep -nE "apis/|api/|fragment/" Clients/platform/backend/urls.py
   ```
   A route absent from platform's `urls.py` = the feature is **blocked**, not
   ported. Record it in the plan with the missing backend piece; do not ship a
   page that 404s at runtime and reads as a broken feature.
3. **Compare dependencies** (`package.json` diff) — a port that needs a package
   the platform does not declare is a second blocker.
4. **Compare API signatures** — the same export can differ:
   `cachedNavigation(Astro.url.pathname)` is upstream; platform's takes a
   `LangCode`. Read `platform/frontend/src/lib/api.ts` for the real signature.

## Port

- Copy `pages/`, `components/`, `lib/`, `fusion/` files, then **adapt**:
  - replace cart/ecomm actions with the platform's existing pattern
    (`courses/[slug].astro` links `/contact/`);
  - add missing `lib/api.ts` exports only if the backend route exists;
  - keep the layer rules from `component-structure-check`.
- Delete copied helpers nothing imports. Dead copied code fails type-check and
  looks like a feature that works.

## Verify

```bash
cd Clients/platform/frontend
bun node_modules/astro/astro.js check      # must be 0 errors
```
Then state which routes are ported, which are adapted, and which are blocked
with the exact missing endpoint. Never report a blocked feature as done.
