import { randomBytes } from 'node:crypto';
import { defineConfig, devices } from '@playwright/test';

// Authenticated specs need a real verified allauth account. Keep explicit
// credentials when provided; otherwise use a local test identity and a
// per-run password. globalSetup seeds/refreshes this exact account before the
// workers start, so authenticated tests never depend on manual DB setup.
const E2E_USER_EMAIL = process.env.E2E_USER_EMAIL || 'e2e-playwright@custom-platform';
const E2E_USER_PASSWORD =
  process.env.E2E_USER_PASSWORD || `e2e-${randomBytes(16).toString('hex')}`;
process.env.E2E_USER_EMAIL = E2E_USER_EMAIL;
process.env.E2E_USER_PASSWORD = E2E_USER_PASSWORD;

// A second seeded account with the Moderator role proves the allowed side of
// role-gated profile tabs, fulfilment CRUD and the blog queue in the browser
// suite. It replaces the former manual E2E_MODERATOR_* skip.
const E2E_MODERATOR_EMAIL =
  process.env.E2E_MODERATOR_EMAIL || 'e2e-moderator@custom-platform';
const E2E_MODERATOR_PASSWORD =
  process.env.E2E_MODERATOR_PASSWORD || E2E_USER_PASSWORD;
process.env.E2E_MODERATOR_EMAIL = E2E_MODERATOR_EMAIL;
process.env.E2E_MODERATOR_PASSWORD = E2E_MODERATOR_PASSWORD;

/**
 * Playwright E2E for Custom Platforms Landing (custom-platform) — full
 * feature surface: static Astro pages + the Django/Wagtail backend roads
 * (learning, fragments, APIs, admin).
 *
 * Defaults target the dev stack: Astro on :3000 (dev server proxies
 * /apis, /fragment, /api, /admin, /static, /media, /learning to the
 * backend on :8074). Override via env:
 *
 *   E2E_FRONTEND_URL=http://127.0.0.1:3000 npm run test:e2e
 *   E2E_BACKEND_URL=http://127.0.0.1:8074 npm run test:e2e
 *
 * NOTE: this workspace resolves `@playwright/test` through a symlink into
 * formints/tests/pos-e2e's node_modules (offline reuse of the installed
 * runner + browsers); a plain `npm install` after adding the devDependency
 * replaces it.
 */
const FRONTEND_URL = process.env.E2E_FRONTEND_URL || 'http://127.0.0.1:3000';
const BACKEND_URL = process.env.E2E_BACKEND_URL || 'http://127.0.0.1:8074';

export default defineConfig({
  testDir: './e2e',
  // The seeded authenticated specs and the dev backend share one SQLite
  // database. Running spec files concurrently produced real timeouts and
  // "database is locked" errors, so serialize the browser suite against this
  // local stack. This is a harness constraint, not a product assertion.
  fullyParallel: false,
  retries: 1,
  workers: 1,
  timeout: 30_000,
  expect: { timeout: 10_000 },
  reporter: [
    ['list'],
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
  ],
  globalSetup: './e2e/global-setup.ts',
  use: {
    baseURL: FRONTEND_URL,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
  ],
  webServer: {
    command: 'npm run dev',
    url: FRONTEND_URL,
    reuseExistingServer: true,
    timeout: 120_000,
    // The dev toolbar injects an `<h1>` of its own (see astro.config.mjs);
    // disable it so page-level heading assertions target the page.
    env: { ASTRO_DEV_TOOLBAR: '0' },
  },
});

export { FRONTEND_URL, BACKEND_URL };
