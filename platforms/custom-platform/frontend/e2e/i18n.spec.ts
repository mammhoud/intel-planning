import { expect, test } from '@playwright/test';
import { BACKEND_URL } from '../playwright.config';

/**
 * Server-side language preference — the backend persists `django_language`
 * and renders the document with the matching `lang`/`dir` before any client
 * script runs. Page copy is authored in English (translation overlays are not
 * seeded), so these tests cover direction and persistence, not translated
 * copy.
 */
test('ar preference renders the backend document RTL with the language persisted', async ({ page }) => {
  // Seed the preference before the first request: the backend creates a
  // session language on first visit, and that session value would otherwise
  // beat a cookie added afterwards.
  await page.context().addCookies([
    { name: 'django_language', value: 'ar', url: BACKEND_URL },
  ]);
  await page.addInitScript(() => localStorage.setItem('fusion-lang', 'ar'));

  const response = await page.goto(`${BACKEND_URL}/`);
  expect(response?.status()).toBe(200);

  // Server-rendered <html> carries lang + dir BEFORE any client script runs.
  const raw = await response!.text();
  expect(raw).toContain('<html lang="ar" dir="rtl"');
  await expect(page.locator('html')).toHaveAttribute('lang', 'ar');
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');

  // The page still renders its real content (English copy, RTL direction).
  await expect(page.locator('h1').first()).toBeVisible();
  await expect(page.locator('header')).toBeVisible();
});

test('ar preference keeps the products page RTL and readable', async ({ page }) => {
  await page.context().addCookies([
    { name: 'django_language', value: 'ar', url: BACKEND_URL },
  ]);
  await page.addInitScript(() => localStorage.setItem('fusion-lang', 'ar'));

  const response = await page.goto(`${BACKEND_URL}/products/`);
  expect(response?.status()).toBe(200);

  const raw = await response!.text();
  expect(raw).toContain('<html lang="ar" dir="rtl"');
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
  await expect(page.locator('h1').first()).toBeVisible();
});

test('without a language preference the backend stays English and LTR', async ({ page }) => {
  const response = await page.goto(`${BACKEND_URL}/`);
  expect(response?.status()).toBe(200);
  expect(await response!.text()).toContain('<html lang="en"');

  await expect(page.locator('html')).toHaveAttribute('lang', 'en');
  await expect(page.locator('html')).toHaveAttribute('dir', 'ltr');
  await expect(page.locator('h1').first()).toBeVisible();
});
