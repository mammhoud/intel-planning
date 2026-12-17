import { expect, test } from '@playwright/test';

/**
 * Events — retired.
 *
 * The calendar was folded into the webinar library. `/events/` stays as a
 * permanent redirect so inbound links and search results keep working.
 */
test('retired events calendar permanently redirects to the webinar library', async ({ page, request }) => {
  const direct = await request.get('/events/', { maxRedirects: 0 });
  expect(direct.status()).toBe(301);
  expect(direct.headers()['location']).toContain('/webinars/');

  await page.goto('/events/');
  await expect(page).toHaveURL(/\/webinars\/$/);
  await expect(page.locator('#catalog')).toBeVisible();
  await expect(page.locator('#catalog a[href^="/webinars/"]').first()).toBeVisible();
});
