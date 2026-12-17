import { expect, test, type Page } from '@playwright/test';

/**
 * Event registration — the five states the checkout must never get wrong.
 *
 * The `/events/<slug>/` document is prerendered, so the live half is
 * `<EventCheckout />`: it fetches `/apis/events/<slug>/detail/` when it mounts
 * and prices the order again on `/checkout/`. These specs drive that contract
 * from the browser side, with the two API responses stubbed so each state is
 * deterministic (the real backend contract is covered by
 * `backend/apps/pages/events/tests/`):
 *
 *   1. signed-out visitor → sign-in gate, no booking form
 *   2. full event        → 0 seats left, submit disabled
 *   3. free event        → booking confirms without any payment step
 *   4. paid event        → a declined card surfaces Stripe's message
 *   5. paid event        → a confirmed card returns to `?payment=success`
 *
 * The page itself must exist for any of this, so it needs the seeded events
 * fixture (`backend/assets/fixtures/events.json`). Without it the detail route
 * 404s and the spec skips instead of failing on missing data.
 */

const SLUG = process.env.E2E_EVENT_SLUG || 'medical-writing-workshop';
const PATH = `/events/${SLUG}/`;

const DETAIL = `**/apis/events/${SLUG}/detail/`;
const CHECKOUT = `**/apis/events/${SLUG}/checkout/`;

interface TicketOverrides {
  id?: number;
  price?: string;
  seats_remaining?: number | null;
}

function ticket({ id = 1, price = '0.00', seats_remaining = null }: TicketOverrides = {}) {
  return {
    id,
    name: 'General admission',
    description: '',
    price,
    currency: 'USD',
    capacity: null,
    seats_remaining,
    is_free: Number(price) === 0,
    sales_open: true,
  };
}

function registration(status = 'confirmed', total = '0.00') {
  return {
    id: 9001,
    status,
    event: SLUG,
    event_title: 'Seeded event',
    event_start: null,
    event_end: null,
    event_location: '',
    ticket: null,
    quantity: 1,
    unit_price: total,
    total,
    currency: 'USD',
    contact_email: 'visitor@example.org',
    created_at: '2026-11-04T00:00:00Z',
    confirmed_at: status === 'confirmed' ? '2026-11-04T00:00:00Z' : null,
    attendees: [],
  };
}

function detail(overrides: Record<string, unknown> = {}) {
  return {
    slug: SLUG,
    title: 'Seeded event',
    description: '',
    start_date: '2026-12-01T10:00:00Z',
    end_date: '2026-12-01T12:00:00Z',
    timezone: 'UTC',
    location: 'Virtual',
    is_online: true,
    online_join_url: '',
    is_free: true,
    min_quantity: 1,
    seats_remaining: null,
    tickets: [ticket()],
    authenticated: true,
    my_registration: null,
    ...overrides,
  };
}

/** Serve one detail payload to the hydrated widget. */
async function mockDetail(page: Page, overrides: Record<string, unknown> = {}): Promise<void> {
  await page.route(DETAIL, (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(detail(overrides)),
    }),
  );
}

/** Serve one checkout result (the real route is POST-only). */
async function mockCheckout(page: Page, body: Record<string, unknown>): Promise<void> {
  await page.route(CHECKOUT, (route) =>
    route.fulfill({
      status: 201,
      contentType: 'application/json',
      body: JSON.stringify(body),
    }),
  );
}

/**
 * Open the page and wait until the widget has hydrated.
 *
 * Skips (rather than fails) when the event route is not built: that only
 * happens on a stack whose events fixture has not been loaded.
 */
async function openEvent(page: Page): Promise<void> {
  const response = await page.goto(PATH, { waitUntil: 'domcontentloaded' });
  test.skip(response?.status() !== 200, `${PATH} is not built — load backend/assets/fixtures/events.json`);

  const widget = page.locator('.fu-checkout');
  await expect(widget).toBeVisible({ timeout: 20_000 });
  // The refund note only exists inside the `status === 'ready'` branch, so it
  // is the reliable marker that the live detail payload has arrived.
  await expect(widget.getByText(/free cancellation until the event starts/i)).toBeVisible({
    timeout: 20_000,
  });
}

/**
 * Stub Stripe.js in the page: the widget only mounts Elements on a paid
 * checkout, and we assert our own handling rather than Stripe's UI.
 */
async function stubStripe(page: Page, outcome: 'declined' | 'confirmed'): Promise<void> {
  await page.addInitScript((mode: string) => {
    (window as unknown as { Stripe: unknown }).Stripe = () => ({
      elements: () => ({
        create: () => ({ mount: () => undefined }),
      }),
      confirmPayment: async () =>
        mode === 'declined' ? { error: { message: 'Your card was declined.' } } : {},
    });
  }, outcome);
}

test.describe('event registration', () => {
  test('a signed-out visitor gets the sign-in gate, never the booking form', async ({ page }) => {
    await mockDetail(page, { authenticated: false });
    await openEvent(page);

    const widget = page.locator('.fu-checkout');
    await expect(widget.getByRole('button', { name: /sign in to register/i })).toBeVisible();
    await expect(widget.getByRole('button', { name: /reserve my seat|continue to payment/i })).toHaveCount(0);
  });

  test('a full event shows zero seats left and disables booking', async ({ page }) => {
    await mockDetail(page, {
      is_free: false,
      seats_remaining: 0,
      tickets: [ticket({ price: '25.00', seats_remaining: 0 })],
    });
    await openEvent(page);

    const widget = page.locator('.fu-checkout');
    await expect(widget.getByText(/0\s+seats left/i)).toBeVisible({ timeout: 20_000 });
    await expect(widget.getByRole('button', { name: /continue to payment/i })).toBeDisabled();
  });

  test('a free event confirms the seat without a payment step', async ({ page }) => {
    await mockDetail(page, { is_free: true });
    await mockCheckout(page, { registration: registration('confirmed', '0.00'), payment: null });
    await openEvent(page);

    const widget = page.locator('.fu-checkout');
    await expect(widget.getByText(/^Free$/).first()).toBeVisible({ timeout: 20_000 });

    await widget.getByRole('button', { name: /reserve my seat/i }).click();
    // A confirmed seat replaces the form with the "your seat" panel.
    await expect(widget.getByText(/you are registered for this event/i)).toBeVisible({
      timeout: 20_000,
    });
    await expect(widget.getByRole('button', { name: /cancel registration/i })).toBeVisible();
  });

  test('a declined card surfaces the provider message', async ({ page }) => {
    await stubStripe(page, 'declined');
    await mockDetail(page, {
      is_free: false,
      seats_remaining: 10,
      tickets: [ticket({ id: 2, price: '25.00', seats_remaining: 10 })],
    });
    await mockCheckout(page, {
      registration: registration('pending', '25.00'),
      payment: {
        provider: 'stripe',
        client_secret: 'pi_test_secret',
        publishable_key: 'pk_test_key',
        return_url: `${PATH}?payment=success`,
      },
    });
    await openEvent(page);

    const widget = page.locator('.fu-checkout');
    await widget.getByRole('button', { name: /continue to payment/i }).click();
    await widget.getByRole('button', { name: /pay and confirm/i }).click();

    await expect(widget.getByText('Your card was declined.')).toBeVisible({ timeout: 20_000 });
  });

  test('a confirmed card returns to the success URL', async ({ page }) => {
    await stubStripe(page, 'confirmed');
    await mockDetail(page, {
      is_free: false,
      seats_remaining: 10,
      tickets: [ticket({ id: 2, price: '25.00', seats_remaining: 10 })],
    });
    await mockCheckout(page, {
      registration: registration('pending', '25.00'),
      payment: {
        provider: 'stripe',
        client_secret: 'pi_test_secret',
        publishable_key: 'pk_test_key',
        return_url: `${PATH}?payment=success`,
      },
    });
    await openEvent(page);

    const widget = page.locator('.fu-checkout');
    await widget.getByRole('button', { name: /continue to payment/i }).click();
    await widget.getByRole('button', { name: /pay and confirm/i }).click();

    await page.waitForURL(/payment=success/, { timeout: 20_000 });
  });
});
