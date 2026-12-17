import { expect, test } from '@playwright/test';

/**
 * Server-rendered allauth and Wagtail entrance pages through the Astro proxy.
 * These are the no-JS/fallback road, so they must stay styled and every
 * internal entrance link must resolve instead of dead-ending.
 */

test('allauth entrance pages render branded and resolve their links', async ({ page, request }) => {
  for (const path of ['/accounts/login/', '/accounts/signup/', '/accounts/password/reset/']) {
    const response = await page.goto(path);
    expect(response?.status(), path).toBe(200);
    await expect(page.locator('.auth-card')).toBeVisible();
    await expect(page.locator('link[href*="/static/css/fusion.css"]')).toHaveCount(1);
  }

  await page.goto('/accounts/login/');
  const links = await page.locator('.auth-card a[href^="/accounts/"]').evaluateAll((nodes) =>
    Array.from(new Set(nodes.map((node) => (node as HTMLAnchorElement).getAttribute('href'))))
      .filter((href): href is string => Boolean(href)),
  );
  for (const href of links) {
    // Social-provider buttons are configuration-dependent; the account pages
    // (signup, reset, sign-in) must always resolve.
    if (/\/accounts\/(github|google)\//.test(href)) continue;
    const response = await request.get(href, { maxRedirects: 0 });
    expect(response.status(), `${href} should resolve`).toBeLessThan(400);
  }
});

test('Wagtail admin login renders through the frontend proxy', async ({ page }) => {
  const response = await page.goto('/admin/login/');
  expect(response?.status()).toBe(200);
  await expect(page.locator('input[name="username"]')).toBeVisible();
  await expect(page.locator('input[name="password"]')).toBeVisible();
  await expect(page.locator('link[href*="wagtailadmin/css"]')).toHaveCount(1);
});