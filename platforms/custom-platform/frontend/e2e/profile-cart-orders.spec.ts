import { expect, test, type Page } from '@playwright/test';

/**
 * Account + commerce journey on the real backend routes.
 *
 * playwright.config.ts supplies E2E_USER_EMAIL / E2E_USER_PASSWORD and
 * e2e/global-setup.ts seeds the verified account before workers start. The
 * account is refreshed on every run, so signup's mandatory email verification
 * never blocks the suite. Explicit credentials still override the defaults.
 */
const USER_EMAIL = process.env.E2E_USER_EMAIL || '';
const USER_PASSWORD = process.env.E2E_USER_PASSWORD || '';
const MODERATOR_EMAIL = process.env.E2E_MODERATOR_EMAIL || '';
const MODERATOR_PASSWORD = process.env.E2E_MODERATOR_PASSWORD || '';
if (!USER_EMAIL || !USER_PASSWORD) {
  throw new Error('Authenticated E2E credentials were not provisioned.');
}

async function signIn(page: Page, email = USER_EMAIL, password = USER_PASSWORD) {
  await goto(page, '/accounts/login/');
  await page.fill('input[name="login"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL((url) => !url.pathname.startsWith('/accounts/login/'));
}

/**
 * Navigate without waiting for the window `load` event.
 *
 * Both render roads pull fonts (Google) and JS (unpkg) from third-party
 * hosts, so `load` fires only after every CDN asset settles — several
 * seconds cold, and enough to eat a 30s test budget on a spec that signs in
 * and walks five pages. Every assertion below then waits for a concrete
 * element or URL, which is both stricter and independent of the CDN.
 */
async function goto(page: Page, url: string) {
  return page.goto(url, { waitUntil: 'domcontentloaded' });
}

async function clearCart(page: Page) {
  await goto(page, '/components/ecomm/');
  // The cart region is HTMX-swapped as a whole, so a click can land on a row
  // the swap already detached. Loop against the API's truth (the cart the
  // later assertions read) instead of the DOM, and treat a detached row as
  // "already removed — re-check" rather than a failure.
  const remove = page.getByRole('button', { name: 'Remove' });
  for (let attempt = 0; attempt < 40; attempt += 1) {
    if ((await cartState(page)).count === 0) return;
    if (await remove.count()) {
      try {
        await remove.first().click({ timeout: 5_000 });
      } catch {
        // The row re-rendered between the count and the click: either the
        // line is already gone, or the next loop sees a fresh button.
      }
    }
    await page.waitForTimeout(150);
  }
  // An empty cart is this helper's contract — every caller asserts counts.
  expect((await cartState(page)).count).toBe(0);
}

async function cartState(page: Page) {
  const response = await page.request.get('/apis/shop/');
  expect(response.ok()).toBeTruthy();
  return (await response.json()).cart as {
    count: number;
    total: string;
    currency: string;
    lines: Array<{ product_id: number; quantity: number; line_total: string }>;
  };
}

test.describe('profile and commerce', () => {
  test('profile creates and edits settings through the tab surface', async ({ page }) => {
    await signIn(page);
    await goto(page, '/profile/');
    await expect(page.getByRole('heading', { name: 'Profile and settings' })).toBeVisible();

    const tabs = page.locator('.profile__tabs a[role="tab"]');
    expect(await tabs.count()).toBeGreaterThanOrEqual(8);
    await expect(page.locator('.profile__stats')).toBeVisible();
    await expect(page.locator('.profile__roles')).toContainText(/Member|Staff|Superuser|Editor|Moderator/);

    await tabs.filter({ hasText: 'Details' }).click();
    await expect(page).toHaveURL(/\/profile\/settings\/details\/$/);
    await expect(page.locator('[data-profile-tab="details"]')).toBeVisible();
    const company = `E2E Co ${Date.now()}`;
    await page.fill('input[name="company"]', company);
    await page.getByRole('button', { name: 'Save changes' }).click();
    await expect(page.getByText('Saved.')).toBeVisible();

    await page.reload();
    await expect(page.locator('input[name="company"]')).toHaveValue(company);

    await goto(page, '/profile/settings/notifications/');
    await expect(page.locator('[data-profile-tab="notifications"]')).toBeVisible();
    const emailToggle = page.locator('input[name="email_notifications"]');
    await expect(emailToggle).toBeVisible();
    const wasChecked = await emailToggle.isChecked();
    if (wasChecked) await emailToggle.uncheck();
    else await emailToggle.check();
    await page.getByRole('button', { name: 'Save changes' }).click();
    await expect(page.getByText('Saved.')).toBeVisible();

    await page.reload();
    await expect(page.locator('input[name="email_notifications"]')).toBeChecked({ checked: !wasChecked });
  });

  test('guest cart survives reload and merges into the account after sign-in', async ({ page }) => {
    await page.context().clearCookies();
    await goto(page, '/shop/');
    await page.getByRole('button', { name: 'Add to cart' }).first().click();
    await expect(page.locator('#shop-cart')).toContainText('(1)');

    await page.reload();
    await expect(page.locator('#shop-cart')).toContainText('(1)');

    await signIn(page);
    await goto(page, '/shop/');
    await expect(page.locator('#shop-cart')).toContainText('(1)');
    const state = await cartState(page);
    expect(state.count).toBe(1);

    await clearCart(page);
  });

  test('cart add, quantity, remove, API totals and checkout stay consistent', async ({ page }) => {
    await signIn(page);
    await clearCart(page);
    await goto(page, '/shop/');
    const addButtons = page.getByRole('button', { name: 'Add to cart' });
    await expect(addButtons.first()).toBeVisible();

    await addButtons.nth(0).click();
    await expect(page.locator('#shop-cart')).toContainText('(1)');
    let state = await cartState(page);
    expect(state.count).toBe(1);
    expect(state.lines).toHaveLength(1);
    expect(state.lines[0].line_total).toBe(state.total);

    await page.locator('#shop-cart button[aria-label="Increase quantity"]').first().click();
    await expect.poll(async () => (await cartState(page)).count).toBe(2);
    state = await cartState(page);
    expect(state.lines[0].quantity).toBe(2);
    expect(Number(state.lines[0].line_total)).toBeCloseTo(Number(state.total), 2);

    await page.reload();
    await expect(page.locator('#shop-cart')).toContainText('(2)');
    expect((await cartState(page)).count).toBe(2);

    await page.locator('#shop-cart button[aria-label="Remove"]').first().click();
    await expect.poll(async () => (await cartState(page)).count).toBe(0);
    await expect(page.locator('#shop-cart')).toContainText('(0)');

    await addButtons.nth(1).click();
    await expect.poll(async () => (await cartState(page)).count).toBe(1);
    state = await cartState(page);
    const expectedTotal = state.total;

    await goto(page, '/components/ecomm/');
    await expect(page.getByRole('heading', { name: 'Your cart' })).toBeVisible();
    await expect(page.locator('[data-cart-line]')).toHaveCount(1);
    const cartTotal = (await page.locator('[data-cart-total]').innerText()).trim();
    expect(Number(cartTotal)).toBeCloseTo(Number(expectedTotal), 2);
    await expect(page.locator('[data-cart-currency]')).toHaveText(state.currency);

    await page.fill('input[name="email"]', USER_EMAIL);
    await page.getByRole('button', { name: 'Checkout' }).click();
    await expect(page).toHaveURL(/\/components\/ecomm\/orders\/(\d+)\/$/);
    const orderId = page.url().match(/\/orders\/(\d+)\/$/)?.[1];
    expect(orderId).toBeTruthy();
    await expect(page.getByRole('heading', { name: `Order #${orderId}` })).toBeVisible();
    await expect(page.locator('[data-order-status]')).toContainText(/Payment received/i);
    await expect(page.locator('[data-order-total]')).toHaveText(cartTotal);

    const afterCheckout = await cartState(page);
    expect(afterCheckout.count).toBe(0);
    expect(afterCheckout.total).toBe('0.00');

    await page.getByRole('link', { name: /All orders/i }).click();
    await expect(page.getByRole('heading', { name: 'Your orders' })).toBeVisible();
    await expect(page.locator(`section a[href="/components/ecomm/orders/${orderId}/"]`)).toBeVisible();
  });

  test('shop island checkout captures an order and links its receipt', async ({ page }) => {
    await signIn(page);
    await clearCart(page);
    await goto(page, '/shop/');
    await page.getByRole('button', { name: 'Add to cart' }).first().click();
    await expect(page.locator('#shop-cart')).toContainText('(1)');
    await page.locator('#shop-cart input[name="email"]').fill(USER_EMAIL);
    await page.locator('#shop-cart').getByRole('button', { name: 'Checkout' }).click();
    await expect(page.locator('.shop-island__status')).toContainText(/Order #\d+ captured/);
    await expect(page.locator('.shop-island__status')).toContainText(/payment received/i);
    const receipt = page.locator('#shop-cart a', { hasText: /View order #/ });
    await expect(receipt).toBeVisible();
    await receipt.click();
    await expect(page.getByRole('heading', { name: /Order #\d+/ })).toBeVisible();
  });

  test('removing the last cart line hides the header cart control', async ({ page }) => {
    await signIn(page);
    await clearCart(page);
    await goto(page, '/shop/');
    const add = page.getByRole('button', { name: 'Add to cart' }).first();
    await add.click();
    await expect(page.locator('#shop-cart')).toContainText('(1)');
    const cartLink = page.locator('[data-cart-link]').first();
    await expect(cartLink).toBeVisible();

    await cartLink.click();
    await page.getByRole('button', { name: 'Remove' }).first().click();
    await expect(page.getByText('Your cart is empty.')).toBeVisible();
    await expect(page.locator('[data-cart-link]').first()).toBeHidden();
  });

  test('role-gated profile tab and order queue deny a member and allow a moderator', async ({ page }) => {
    await signIn(page);
    await goto(page, '/profile/settings/');
    await expect(page.locator('.profile__tabs a[href="/profile/settings/moderation/"]')).toHaveCount(0);
    const deniedTab = await goto(page, '/profile/settings/moderation/');
    expect(deniedTab?.status()).toBe(404);
    const deniedQueue = await goto(page, '/components/ecomm/order/');
    expect(deniedQueue?.status()).toBe(403);

    // Moderator credentials are provisioned by e2e/global-setup.ts, so the
    // moderator half of this test now runs in every full suite execution.
    await page.context().clearCookies();
    await signIn(page, MODERATOR_EMAIL, MODERATOR_PASSWORD);
    await goto(page, '/profile/settings/');
    const moderationTab = page.locator('.profile__tabs a[href="/profile/settings/moderation/"]');
    await expect(moderationTab).toBeVisible();
    await moderationTab.click();
    await expect(page).toHaveURL(/\/profile\/settings\/moderation\/$/);
    await expect(page.locator('[data-profile-tab="moderation"]')).toBeVisible();

    const queue = await goto(page, '/components/ecomm/order/');
    expect(queue?.status()).toBe(200);
    await expect(page.getByRole('heading').first()).toBeVisible();
  });
});
