import { expect, test } from '@playwright/test';
import { BACKEND_URL } from '../playwright.config';

test('profile is backend-owned and gated for signed-out visitors', async ({ page, request }) => {
  // `/profile/` is the Django account surface (session-dependent, HTMX tabs),
  // NOT a static Astro page — see structa-landing.yml, which routes it to the
  // backend. If a static shell ever shadows it again, this fails.
  const direct = await request.get(`${BACKEND_URL}/profile/`, { maxRedirects: 0 });
  expect([200, 302, 303]).toContain(direct.status());
  expect(direct.status(), '/profile/ must not 404').not.toBe(404);
  if (direct.status() !== 200) {
    expect(direct.headers()['location']).toContain('/accounts/login/');
  }

  // Through the frontend proxy a signed-out visitor lands on the real sign-in
  // surface — proving the Astro road hands /profile/ to the backend.
  await page.goto('/profile/');
  await expect(page).toHaveURL(/\/accounts\/login\//);
});

test('profile settings remains a backend-owned auth route', async ({ request }) => {
  const response = await request.get(`${BACKEND_URL}/profile/settings/`, { maxRedirects: 0 });
  expect([200, 302, 303]).toContain(response.status());
  expect(response.status()).not.toBe(404);
});

test('seeded blog detail renders article enhancements and comments surface', async ({ page }) => {
  const response = await page.goto('/blog/why-landing-pages-as-documents/');
  expect(response?.status()).toBe(200);
  // The article hero starts as a skeleton; wait for hydration to swap it in.
  await expect(page.locator('body')).not.toHaveClass(/is-hydrating/, { timeout: 15_000 });
  await expect(page.locator('h1.hero__heading')).toBeVisible();
  await expect(page.getByText('Comments', { exact: true })).toBeVisible();
  await expect(page.getByText(/sign in to join the conversation|leave a comment/i)).toBeVisible();
});
