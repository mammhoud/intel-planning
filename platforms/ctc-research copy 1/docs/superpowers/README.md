# Operit Custom Platform Research — plans, specs & operations

> **Product:** `Clients/ctc-research/` (merged Operit Custom Platform Research + CTC product) · **Status:** Current · **Updated:** 2026-11-13
> **Workspace registry:** [`../../../../docs/plans/README.md`](../../../../docs/plans/README.md)
> **Merge provenance:** [`../../MERGE.md`](../../MERGE.md)

Entry point for the merged product's product-local documents. Workspace-wide
plans stay in [`docs/plans/`](../../../../docs/plans/README.md); this directory
owns only documents that describe this product.

The merged tree is the union of the CTC course/LMS product and the Evidara event
product. `Clients/operit-custom-platform/` was a separate tree until 2026-11-13; it was retired
after the union was verified to contain every one of its files (see
[`MERGE.md`](../../MERGE.md) and the workspace deletion manifest, DOC-0045).

| Document | Type | Status | Notes |
|---|---|:--:|---|
| [`operit-custom-platform-operations.md`](operit-custom-platform-operations.md) | Operations guide | Current | Local commands, env vars, seeded users, ports, HTTP expectations |

## Completed documents (archived 2026-11-13)

Both completed documents were deleted from this directory on 2026-11-13 in line
with the [lifecycle policy](../../../../docs/plans/document-lifecycle.md):
completed work is recorded with evidence and the file removed once superseded.

| Document | Outcome | Replacement | Archive |
|---|---|---|---|
| `plans/2026-11-05-courses-removal-and-event-controls.md` | Event controls (Phases 5–8) shipped; residual course cleanup completed 2026-11-12; LMS-removal phases superseded by the union | [`MERGE.md`](../../MERGE.md) | DOC-0047 |
| `specs/2026-11-04-cms-variations-and-theme-presets.md` | Implemented — slider variants + site-wide `theme_preset` (`apps/content/models/settings.py`, `HomeSlider.astro`) | [`MERGE.md`](../../MERGE.md) | DOC-0046 |

Both files are preserved byte-for-byte in
`Clients/tmp/ctc-completed-plans-2026-11-13.tar.gz`
(sha256 `528fba56efe7e5faacad7adad78217566323e7b7bfda17b1eff4e961408b0cbd`);
the restore test extracted it back to matching per-file hashes. They are also
untracked in this submodule, so the archive — not git history — is the rollback
path.

## Open follow-ups

Carried from [`MERGE.md`](../../MERGE.md) §"Verification performed":

1. **`makemigrations --check` drift — resolved 2026-11-13.** The drift was a
   model-state reconciliation problem, not stale field options: `accounts`
   registers only `AuthEmailTemplate` and re-exports the rest from
   `apps/domain`/`apps/handlers` (their own tables and migrations), while
   `apps/pages/blog` is a reconstructed model set whose original migrations are
   missing. Ownership therefore sits with `handlers`/`domain`/the reconstructed
   blog models, and the stale state was cleared with four state-only
   `SeparateDatabaseAndState` migrations (`accounts.0003`, `blog.0002`,
   `lms.0004`, `products.0002`) whose `database_operations` is empty. No table is
   created, altered or dropped; `makemigrations --check` is clean and
   `sqlmigrate` prints `(no-op)` for each.
2. **Live-database schema audit** — the state-only migrations reconcile Django's
   bookkeeping, not the physical schema. First pass against `dev_db.sqlite3`
   (2026-11-13): `products_cart.id` is already `char(32)` (UUID), matching the
   model; the legacy `accounts_*` tables (`service`, `tag`, `taggeditem`,
   `formsubmission`, `privacy*`, `terms*`) all hold 0 rows; the one real mismatch
   is `AuthEmailTemplate`, whose data still sits in
   `accounts_registration_authemailtemplate` while the model expects
   `accounts_authemailtemplate` (0 rows, so a rename is trivial when authorised).
   Because the operations are state-only, no ORM query behavior changed — a
   runtime read uses the model's `_meta`, not migration state.
3. **Migrations against a live database** have not been run.
4. **Playwright E2E — runs green on 2026-11-13** against a local stack
   (`runserver` 5071 + Astro 3003): **78 passed, 0 failed, 1 flaky (passes on
   retry), 11 skipped**. The macOS 12 blocker was the runner, not the code: the
   pinned `@playwright/test` wanted Chromium build 1234, which
   `playwright install` refuses on this host. Installing `@playwright/test@1.49.1`
   (`npm install --no-save`, matching the cached `chromium-1148`) makes the suite
   run; `package.json`/`package-lock.json` were restored afterwards, so the pin
   lives only in `node_modules` and a reinstall drops it. The two
   `courses.spec.ts` failures were stale copy assertions for a syllabus UI this
   tree never rendered (the shipped page has a description/objectives body plus
   an instructor/duration/level/price sidebar); the spec now asserts the shipped
   page.

   Reproduce (backend `:5071`, frontend `:3003`):

   ```bash
   cd Clients/ctc-research/frontend
   npm install --no-save --no-package-lock @playwright/test@1.49.1
   E2E_FRONTEND_URL=http://127.0.0.1:3003 E2E_BACKEND_URL=http://127.0.0.1:5071 \
     npx playwright test --workers=2
   ```

   Passing specs: `locales` 21, `pages` 18, `backend` 7, `hero-evidence` 6,
   `site` 6, `courses` 4, `auth-profile-blog` 2, `chat-consent` 2,
   `header-slider-motion` 2, `outcomes` 2, `reveal-cards` 2, `skeleton` 2,
   `tasks` 2, `login-smoke` 1, `reveal` 1. The 11 skips are credential- or
   provider-gated (Wagtail admin sign-in, signed-in profile/blog, the five
   event payment scenarios) plus one `test.fixme`.
5. **Browser render review** — done for the public site and the dashboard on
   2026-11-13. Public: `/`, `/courses/` and `/events/` render with live data (the
   home page lists Courses **and** Events under "Programmes", `/courses/` shows
   the seeded "QA Evidence Course" — $100, 4h, EN — from the LMS API, and
   `/events/` renders 24 cards). Dashboard: `/`, `/events/`, `/registrations/`,
   `/courses/` all serve 200, unauthenticated traffic is redirected to
   `/login?next=/`, and bad credentials are rejected. **Authenticated dashboard
   pages were not reviewed**: the seeded `admin`/`qa-e2e` accounts do not accept
   the documented dev password, and no credentials are committed.

## Conventions

- Write a plan before multi-step work; update it in place when the work lands.
- Name plan files `YYYY-MM-DD-<slug>.md` under `plans/`; design-only documents go under `specs/`.
- Every document gets a row above and a link from the workspace registry.
- Completed work is recorded with evidence, then archived and deleted
  ([lifecycle policy](../../../../docs/plans/document-lifecycle.md)).

## Related

- [`../../MERGE.md`](../../MERGE.md) — merge provenance, union wiring, dashboard
- [`../../findings.md`](../../findings.md) — verified recon notes
- [`../../CHANGELOG.md`](../../CHANGELOG.md) — shipped changes
- [`../../AGENTS.md`](../../AGENTS.md) — product-scoped agent guidance
- [`../../README.md`](../../README.md) — quickstart and layout
