import { expect, test, type Page } from '@playwright/test';
import { BACKEND_URL, E2E_ADMIN_EMAIL, E2E_ADMIN_PASSWORD } from '../playwright.config';

/**
 * The admin panel is served by Django/Wagtail, not the Astro shell, so the
 * session has to be created on BACKEND_URL. The account already exists; these
 * specs sign in rather than re-running a one-time signup flow.
 */
async function signInToAdmin(page: Page): Promise<void> {
  await page.goto(`${BACKEND_URL}/accounts/login/`, { waitUntil: 'domcontentloaded' });
  await page.getByLabel('Email').fill(E2E_ADMIN_EMAIL);
  await page.getByLabel('Password').fill(E2E_ADMIN_PASSWORD);
  await page.getByRole('button', { name: /sign in/i }).click();
  await page.waitForLoadState('networkidle');
}

test('admin signs in and reaches the Wagtail dashboard', async ({ page }) => {
  if (!E2E_ADMIN_EMAIL || !E2E_ADMIN_PASSWORD) {
    test.skip('E2E_ADMIN_EMAIL/PASSWORD not set; skipping credentialed admin test');
  }

  await signInToAdmin(page);

  const response = await page.goto(`${BACKEND_URL}/admin/`, { waitUntil: 'domcontentloaded' });
  expect(response?.status()).toBe(200);
  expect(page.url()).toContain('/admin/');
  await expect(page).toHaveTitle(/dashboard/i);
  await expect(page.locator('a[href^="/admin/pages/"]').first()).toBeVisible({
    timeout: 15_000,
  });
});

test('admin session opens the Wagtail page explorer without a 403', async ({ page }) => {
  if (!E2E_ADMIN_EMAIL || !E2E_ADMIN_PASSWORD) {
    test.skip('E2E_ADMIN_EMAIL/PASSWORD not set; skipping credentialed admin test');
  }

  await signInToAdmin(page);

  const response = await page.goto(`${BACKEND_URL}/admin/pages/`, {
    waitUntil: 'domcontentloaded',
  });
  expect(response?.status()).toBe(200);
  expect(page.url()).toContain('/admin/pages/');
});
