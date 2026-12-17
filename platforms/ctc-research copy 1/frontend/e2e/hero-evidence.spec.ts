import { expect, test, type Page } from '@playwright/test';

/**
 * Hero evidence panel — the "About the center" footer anchor.
 *
 * `/` renders the shared Hero with the `evidence` prop, so it takes the
 * evidence-panel branch. The about hero draws the CMS media gallery instead,
 * and `/services/` renders neither panel, so neither can host these checks.
 *
 * Guards the regression where the anchor was absolutely positioned inside the
 * panel — `inset-inline-end: 1rem; bottom: 1rem`, sharing those exact
 * coordinates with a decorative `::after` square — so the link could sit on top
 * of the panel copy and the stat grid, and fell outside the panel once the grid
 * wrapped to a single column. It now lives in a flow footer after the figures,
 * right-aligned, and the localized CMS value targets an inner span so a
 * translation can never replace the nested arrow plate.
 *
 * Also guards the hero heading, which overflows the panel: the 
 * accent phrase was `white-space: nowrap`, 978px wide in a 672px column, so the
 * title ran under the panel and squeezed the panel's own grid track.
 */

const PAGE_PATH = '/';

const PANEL = '.hero__evidence';
const TITLE = '.hero__evidence-title';
const TEXT = '.hero__evidence-text';
const GRID = '.hero__evidence-grid';
const ITEM = '.hero__evidence-item';
const FOOTER = '.hero__evidence-footer';
const LINK = '.hero__evidence-link';
const ARROW = '.hero__evidence-link-arrow svg';

/**
 * Open the panel and wait for final font metrics — bounding-box assertions are
 * worthless while the webfont swap can still change the copy's height.
 */
async function openEvidencePanel(page: Page, path: string = PAGE_PATH): Promise<void> {
  const response = await page.goto(path, { waitUntil: 'domcontentloaded' });
  expect(response?.status(), `${path} should be 200`).toBe(200);

  const panel = page.locator(PANEL);
  await expect(panel).toBeVisible();
  await expect(panel.locator(TITLE)).not.toBeEmpty();
  await page.evaluate(() => document.fonts.ready);
}

test('the panel renders its copy, its figures and a footer anchor', async ({ page }) => {
  await openEvidencePanel(page);

  const panel = page.locator(PANEL);
  await expect(panel.locator(TEXT)).not.toBeEmpty();
  await expect(panel.locator('.hero__evidence-value').first()).not.toBeEmpty();
  expect(await panel.locator(ITEM).count(), 'the panel should show its evidence figures').toBeGreaterThanOrEqual(3);

  const link = panel.locator(LINK);
  await expect(link).toBeVisible();
  await expect(link).toHaveAttribute('href', '/about/');
  // The visible label carries the accessible name, so the anchor is announced
  // with the same words it displays (no aria-label that can drift from a
  // localized label). Matched case-insensitively: the browser applies the
  // label's `text-transform: uppercase` when it computes the name.
  await expect(link).toHaveAccessibleName(/about the center/i);
  await expect(link.locator(ARROW)).toBeVisible();
});

test('the footer anchor sits at the bottom-right of the panel, clear of the content', async ({ page }) => {
  await openEvidencePanel(page);

  // The regression: an absolutely positioned anchor painted over the figures.
  await expect(page.locator(LINK)).toHaveCSS('position', 'static');

  const panelBox = await page.locator(PANEL).boundingBox();
  const footerBox = await page.locator(FOOTER).boundingBox();
  const gridBox = await page.locator(GRID).boundingBox();
  const textBox = await page.locator(TEXT).boundingBox();
  const linkBox = await page.locator(LINK).boundingBox();
  expect(panelBox && footerBox && gridBox && textBox && linkBox, 'every measured box should exist').toBeTruthy();
  if (!panelBox || !footerBox || !gridBox || !textBox || !linkBox) return;

  // In flow below the copy and the figures — the anchor used to share their
  // space instead.
  expect(footerBox.y, 'the footer should follow the stat grid').toBeGreaterThanOrEqual(gridBox.y + gridBox.height - 1);
  expect(linkBox.y, 'the anchor should follow the stat grid').toBeGreaterThanOrEqual(gridBox.y + gridBox.height - 1);
  expect(linkBox.y, 'the anchor should follow the panel copy').toBeGreaterThanOrEqual(textBox.y + textBox.height - 1);

  // Right-aligned inside the panel and fully contained by it.
  expect(linkBox.x + linkBox.width).toBeLessThanOrEqual(panelBox.x + panelBox.width + 1);
  expect(linkBox.x + linkBox.width, 'the anchor should hug the panel right edge').toBeGreaterThan(
    panelBox.x + panelBox.width / 2,
  );
  expect(linkBox.y + linkBox.height).toBeLessThanOrEqual(panelBox.y + panelBox.height + 1);
});

test('a narrow viewport keeps every figure and the anchor inside the panel', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await openEvidencePanel(page);

  const panel = page.locator(PANEL);
  const link = panel.locator(LINK);
  await expect(link).toBeVisible();
  await expect(panel.locator(TITLE)).toBeVisible();
  await expect(panel.locator(TEXT)).toBeVisible();
  expect(await panel.locator(ITEM).count(), 'the collapsed grid should still render every figure').toBeGreaterThanOrEqual(3);

  // Nothing spills out of the panel's own box at the single-column collapse.
  const overflow = await panel.evaluate((node) => node.scrollWidth - node.clientWidth);
  expect(overflow, 'panel content should not overflow horizontally').toBeLessThanOrEqual(1);

  const panelBox = await panel.boundingBox();
  const linkBox = await link.boundingBox();
  expect(panelBox && linkBox, 'every measured box should exist').toBeTruthy();
  if (!panelBox || !linkBox) return;
  expect(linkBox.x + linkBox.width).toBeLessThanOrEqual(panelBox.x + panelBox.width + 1);
  expect(linkBox.y + linkBox.height).toBeLessThanOrEqual(panelBox.y + panelBox.height + 1);
});

test('the hero title stays inside its column and clears the panel', async ({ page }) => {
  await openEvidencePanel(page);

  // The accent phrase is nowrap CMS copy of unknown length; it used to be
  // 978px wide inside a 672px column, so the heading ran under the panel and
  // squeezed the panel's grid track from 483px down to 394px. `scrollWidth`
  // reports overflowing inline content, which is exactly the bug.
  const h1 = page.locator('.hero__heading');
  const titleOverflow = await h1.evaluate((node) => node.scrollWidth - node.clientWidth);
  expect(titleOverflow, 'the hero title should not overflow its column').toBeLessThanOrEqual(1);

  const accentRight = await page.locator('.hero__accent').evaluate((node) => node.getBoundingClientRect().right);
  const panelBox = await page.locator('.hero__evidence-panel').boundingBox();
  expect(panelBox, 'the evidence panel should be measurable').toBeTruthy();
  if (!panelBox) return;
  expect(accentRight, 'the accent phrase should not reach under the panel').toBeLessThanOrEqual(panelBox.x + 1);

  // The panel keeps its full column instead of being squeezed by the heading:
  // its copy spans the panel's inner width (minus the 1.5rem padding a side),
  // not a fraction of it.
  const textBox = await page.locator(`${PANEL} ${TEXT}`).boundingBox();
  expect(textBox, 'the panel copy should be measurable').toBeTruthy();
  if (!textBox) return;
  expect(textBox.width, 'the panel copy should span the panel inner width').toBeGreaterThan(panelBox.width - 60);
});

test('the header island condenses on scroll and exposes the nav sweep hook', async ({ page }) => {
  await page.goto(PAGE_PATH, { waitUntil: 'domcontentloaded' });

  const island = page.locator('.site-nav-island');
  await expect(island).toBeVisible();
  await expect(island).not.toHaveClass(/is-scrolled/);

  // The desktop nav links carry the underline-sweep hook, and the active one
  // is marked for assistive tech.
  await expect(page.locator('nav[aria-label="Main"] a').first()).toBeVisible();
  await expect(page.locator('nav[aria-label="Main"] a[aria-current="page"]')).toHaveCount(1);

  // Scrolling deepens the pill's shadow: an opacity fade on the ::before
  // overlay, so no layout or box-shadow animation is involved.
  await page.evaluate(() => window.scrollTo(0, 600));
  await expect(island).toHaveClass(/is-scrolled/);
  await expect
    .poll(() => island.evaluate((node) => getComputedStyle(node, '::before').opacity))
    .toBe('1');
  await expect
    .poll(() => island.evaluate((node) => getComputedStyle(node, '::before').pointerEvents))
    .toBe('none');
});

test('a localized CMS label hydrates the anchor without replacing the arrow plate', async ({ page }) => {
  const localized = 'Méthodes du centre';

  // The seeded payload has no `evidence_panel.link`, so inject one: the
  // regression only fires when the localized write actually happens, because
  // the mapper assigns the value with `textContent`.
  await page.route(/\/apis\/pages\/(home|services)\//, async (route) => {
    const response = await route.fetch();
    const payload = await response.json();
    payload.home_chrome = {
      ...(payload.home_chrome ?? {}),
      evidence_panel: { ...(payload.home_chrome?.evidence_panel ?? {}), link: localized },
    };
    await route.fulfill({ response, json: payload });
  });

  await openEvidencePanel(page, `${PAGE_PATH}?lang=fr`);
  await expect(page.locator('html')).toHaveAttribute('data-localized-ready', 'fr', { timeout: 60_000 });

  const link = page.locator(LINK);
  await expect(link).toContainText(localized);
  // The arrow is a sibling of the localized span, so the textContent write must
  // not have consumed it.
  await expect(link.locator(ARROW)).toHaveCount(1);
  await expect(link.locator(ARROW)).toBeVisible();
  // The accessible name tracks the visible label in every locale.
  await expect(link).toHaveAccessibleName(new RegExp(localized, 'i'));
});
