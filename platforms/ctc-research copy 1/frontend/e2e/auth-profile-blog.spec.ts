import { expect, test } from '@playwright/test';
import { BACKEND_URL, E2E_ADMIN_EMAIL, E2E_ADMIN_PASSWORD } from '../playwright.config';

test('profile shell renders a useful signed-out state', async ({ page }) => {
  const response = await page.goto('/profile/');
  expect(response?.status()).toBe(200);
  await expect(page.locator('.page-header__title').first()).toContainText(/profile/i);
  await expect(page.getByText(/sign in to see your progress|sign in to view your profile/i)).toBeVisible();
});

test('signed-in profile shows the account and organizer workspace', async ({ page }) => {
  if (!E2E_ADMIN_EMAIL || !E2E_ADMIN_PASSWORD) {
    test.skip('E2E_ADMIN_EMAIL/PASSWORD not set; skipping signed-in profile test');
  }

  await page.goto('/', { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => (window as any).__FUSION_AUTH !== undefined, null, { timeout: 15_000 });
  await page.locator('button:has-text("Log In")').first().click();

  const dialog = page.getByRole('dialog', { name: 'Sign in' });
  await expect(dialog).toBeVisible();
  await dialog.locator('input[type="email"]').fill(E2E_ADMIN_EMAIL);
  await dialog.locator('input[type="password"]').fill(E2E_ADMIN_PASSWORD);
  const loginResponse = page.waitForResponse(
    (response) =>
      response.url().includes('/api/auth/browser/v1/auth/login') &&
      response.request().method() === 'POST',
    { timeout: 20_000 },
  );
  await dialog.locator('button:has-text("Sign in")').click();
  expect((await loginResponse).status()).toBe(200);
  await expect(dialog).toBeHidden({ timeout: 15_000 });

  // The modal reloads the page once the session cookie is set.
  await page.waitForTimeout(1_000);
  await page.goto('/profile/', { waitUntil: 'domcontentloaded' });
  await expect(page.getByText(/signed in/i).first()).toBeVisible({ timeout: 15_000 });
  // Staff accounts see the organizer panel the API gates.
  await expect(page.getByText(/publish an event/i).first()).toBeVisible({ timeout: 15_000 });
});

test('profile settings remains a backend-owned auth route', async ({ request }) => {
  const response = await request.get(`${BACKEND_URL}/profile/settings/`, { maxRedirects: 0 });
  expect([200, 302, 303]).toContain(response.status());
  expect(response.status()).not.toBe(404);
});

test('seeded blog detail renders the article and moderated comments surface', async ({ page, request }) => {
  const list = await request.get(`${BACKEND_URL}/api/blog/?per_page=1`);
  expect(list.status()).toBe(200);
  const body = await list.json();
  test.skip(!body.data?.length, 'No published blog posts in this database');

  const response = await page.goto(`/blog/${body.data[0].slug}/`, {
    waitUntil: 'domcontentloaded',
    timeout: 60_000,
  });
  expect(response?.status()).toBe(200);
  await expect(page.locator('h1').first()).toBeVisible();
  await expect(page.getByText('Comments', { exact: true })).toBeVisible();
  await expect(page.getByText(/sign in to join the conversation|leave a comment/i)).toBeVisible();
});
