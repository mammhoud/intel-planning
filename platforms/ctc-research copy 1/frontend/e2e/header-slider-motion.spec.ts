import { expect, test, type Page } from '@playwright/test';

const PAGE_PATH = '/';

/** Home slider data attribute checks — works regardless of which variant is on. */
test('the home slider exposes a motion attribute driven by the backend', async ({ page }) => {
  const response = await page.goto(PAGE_PATH, { waitUntil: 'domcontentloaded' });
  expect(response?.status()).toBe(200);

  const slider = page.locator('[data-testid="home-slider"]');
  await expect(slider).toBeVisible();
  await expect(slider).toHaveAttribute('data-motion');
  const motion = await slider.getAttribute('data-motion');
  expect(['slide', 'fade', 'rise']).toContain(motion);
});

/** Header motion attribute, plus the reveal treatment across a scroll sequence
 *  and the still treatment when the CMS picks 'still'. */
test('the header honours the header_motion data attribute across a scroll sequence', async ({ page }) => {
  const response = await page.goto(PAGE_PATH, { waitUntil: 'domcontentloaded' });
  expect(response?.status()).toBe(200);

  const header = page.locator('header[data-page-variant]');
  await expect(header).toBeVisible();
  await expect(header).toHaveAttribute('data-header-motion');
  const motion = await header.getAttribute('data-header-motion');
  expect(['float', 'reveal', 'still']).toContain(motion);

  const island = page.locator('.site-nav-island');
  await expect(island).toBeVisible();

  if (motion === 'still') {
    // 'still' favours determinism: no scroll-driven class churn we can assert
    // reliably without racing transition end, so just confirm the island exists.
    return;
  }

  // Floating (default) and reveal both react to scroll; we can observe the
  // scrolled pill class after a small scroll.
  await expect(island).not.toHaveClass(/is-hidden/);
  await page.evaluate(() => window.scrollTo(0, 40));
  await expect(island).toHaveClass(/is-scrolled/);

  if (motion === 'reveal') {
    // Reveal should tuck the island away on a deeper downward scroll, then bring
    // it back on an upward scroll. We assert the tuck only after enough scroll so
    // the behaviour is not a transient mount-class.
    await page.evaluate(() => window.scrollTo(0, 900));
    await expect(island).toHaveClass(/is-hidden/);
    await page.evaluate(() => window.scrollTo(0, 200));
    await expect(island).not.toHaveClass(/is-hidden/);
  }
});
