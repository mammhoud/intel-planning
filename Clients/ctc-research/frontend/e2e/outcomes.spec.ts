import { expect, test } from '@playwright/test';

test('homepage makes the research outcomes and next step clear', async ({ page }) => {
  const response = await page.goto('/');
  expect(response?.status()).toBe(200);

  const framework = page.locator('#framework');
  await expect(framework).toBeVisible();
  await expect(framework.locator('h2').first()).toBeVisible();

  // Courses were retired; the programme's next step is the events calendar.
  await expect(page.locator('.hero .btn-primary').first()).toHaveAttribute('href', '/events/');
});

test('homepage hero CTA opens the events programme', async ({ page }) => {
  await page.goto('/');

  const hero = page.locator('.hero').first();
  const cta = hero.getByRole('link', { name: /explore events/i }).first();
  await expect(cta).toHaveAttribute('href', '/events/');

  const response = await page.goto(cta ? await cta.getAttribute('href') || '/events/' : '/events/');
  expect(response?.status()).toBe(200);
  await expect(page.locator('h1').first()).toContainText(/event/i);
});
