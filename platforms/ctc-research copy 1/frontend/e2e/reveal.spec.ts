import { expect, test } from '@playwright/test';

/**
 * Scroll-reveal regression — the `.card.reveal` sections on /projects/.
 *
 * Guards against the CSS specificity bug where the hidden rule
 * `.js .reveal-up` (two classes) out-specified the single-class visible
 * rule `.reveal-up--visible`, leaving every section at `opacity: 0` even
 * after the IntersectionObserver added the visible class. The visible rule
 * must now be `.js .reveal.reveal-visible` (three classes).
 *
 * The assertion checks the *computed* opacity rather than Playwright's
 * visibility: `toBeVisible()` ignores `opacity`, so a stuck element would
 * pass a visibility check but fail here.
 *
 * Requires a frontend build that contains the fix — the deployed site
 * serves the built artifact, so this test stays red until the frontend
 * container is rebuilt with the corrected CSS.
 */

test('projects page reveal cards reach full opacity when scrolled into view', async ({ page }) => {
  const response = await page.goto('/projects/', {
    waitUntil: 'domcontentloaded',
    timeout: 60_000,
  });
  expect(response?.status()).toBe(200);

  const count = await page.locator('.card.reveal').count();
  expect(count, 'the projects page should render at least one reveal card').toBeGreaterThan(0);

  for (let i = 0; i < count; i++) {
    const section = page.locator('.card.reveal').nth(i);
    // Center the section in the viewport: `scrollIntoViewIfNeeded` stops as
    // soon as the element touches the viewport edge, which can leave it in
    // the observer's `rootMargin: -40px` dead zone where it never intersects
    // and therefore never reveals.
    await section.evaluate((node) => node.scrollIntoView({ block: 'center' }));
    await expect
      .poll(
        () => section.evaluate((node) => getComputedStyle(node).opacity),
        { timeout: 10_000, message: `reveal section ${i + 1}/${count} should reach opacity 1` },
      )
      .toBe('1');
  }
});
