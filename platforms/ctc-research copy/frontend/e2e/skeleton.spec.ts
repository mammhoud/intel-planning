import { expect, test } from '@playwright/test';

test('hydration gate shows the branded skeleton, then reveals content', async ({ page }) => {
  // Hold the client script briefly so the `is-hydrating` gate is observable
  // before Alpine boots and clears it.
  await page.route('**/*.js', async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 5000));
    await route.continue();
  });

  await page.goto('/team/', { waitUntil: 'commit' });
  await expect(page.locator('body')).toHaveClass(/is-hydrating/);

  const skeleton = page.locator('[data-hydrate-skeleton]').first();
  await expect(skeleton).toBeVisible({ timeout: 3000 });
  await expect(skeleton.locator('.fusion-skeleton').first()).toBeVisible();

  await expect(page.locator('body')).not.toHaveClass(/is-hydrating/, { timeout: 10_000 });
  await expect(page.locator('[data-hydrate-content]').first()).toBeVisible();
});

test('no JavaScript: the content net keeps the real regions visible', async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();

  await page.goto('/team/', { waitUntil: 'domcontentloaded' });

  await expect(page.locator('html')).not.toHaveClass(/js/);
  await expect(page.locator('[data-hydrate-skeleton]').first()).toBeHidden();
  await expect(page.locator('[data-hydrate-content]').first()).toBeVisible();

  await context.close();
});
