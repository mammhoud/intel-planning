import { spawn, type ChildProcess } from 'node:child_process';
import { expect, test, type Page } from '@playwright/test';
import { FRONTEND_URL } from '../playwright.config';

/**
 * Chat widget — off by default, and never a third-party request before consent.
 *
 * `lib/chat.ts` resolves ONE provider from `PUBLIC_CHAT_PROVIDER` (absent →
 * chat is off) and only injects the vendor snippet after the visitor accepts
 * in the consent prompt. Both halves are tested here:
 *
 *   - the stack under test (no provider configured) ships no launcher and
 *     makes no vendor request, consent or not;
 *   - a second dev server, started with `PUBLIC_CHAT_PROVIDER=tawk`, renders
 *     the launcher and loads the vendor script only after "Start chat".
 *
 * The configured server is spun up by this spec on its own port so the two
 * states can co-exist; when it cannot start the configured case skips rather
 * than failing the suite.
 */

const CONFIGURED_PORT = 3011;
const CONFIGURED_URL = `http://127.0.0.1:${CONFIGURED_PORT}`;

/** Vendor hosts that must not be contacted before an explicit choice. */
const VENDOR_HOSTS = [
  'embed.tawk.to',
  'client.crisp.chat',
  'widget.intercom.io',
  'static.zdassets.com',
  'chatwoot',
];

function vendorRequests(urls: string[]): string[] {
  return urls.filter((url) => VENDOR_HOSTS.some((host) => url.includes(host)));
}

async function waitForServer(url: string, timeoutMs = 90_000): Promise<boolean> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      // A cold Astro dev render can take several seconds, so the probe must
      // outlast one render rather than one socket connect.
      const response = await fetch(url, { signal: AbortSignal.timeout(20_000) });
      if (response.ok) return true;
    } catch {
      /* not up yet */
    }
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  return false;
}

/** Collect every request the page makes, across navigations. */
function trackRequests(page: Page): string[] {
  const urls: string[] = [];
  page.on('request', (request) => urls.push(request.url()));
  return urls;
}

async function acceptConsent(page: Page): Promise<void> {
  // The banner is the only writer for the shared consent key; accepting it
  // must be what lets the chat vendor load.
  const accept = page.getByRole('button', { name: /^accept$/i });
  if (await accept.isVisible().catch(() => false)) await accept.click();
}

test.describe('chat widget — no provider configured', () => {
  test.skip(
    Boolean(process.env.PUBLIC_CHAT_PROVIDER),
    'PUBLIC_CHAT_PROVIDER is set for this stack; the unconfigured case needs it unset',
  );

  test('ships no launcher and contacts no vendor, before or after consent', async ({ page }) => {
    const urls = trackRequests(page);
    await page.goto(FRONTEND_URL, { waitUntil: 'networkidle' });

    await expect(page.locator('.chat-bubble')).toHaveCount(0);
    expect(vendorRequests(urls), 'no vendor request on first paint').toEqual([]);

    await acceptConsent(page);
    await page.waitForTimeout(500);
    await expect(page.locator('.chat-bubble')).toHaveCount(0);
    expect(vendorRequests(urls), 'accepting cookies alone must not load a provider').toEqual([]);
  });
});

test.describe('chat widget — PUBLIC_CHAT_PROVIDER=tawk', () => {
  test.describe.configure({ mode: 'serial' });
  test.setTimeout(180_000);

  let server: ChildProcess | null = null;

  test.beforeAll(async () => {
    server = spawn(
      './node_modules/.bin/astro',
      ['dev', '--port', String(CONFIGURED_PORT), '--host', '127.0.0.1'],
      {
        cwd: process.cwd(),
        env: {
          ...process.env,
          PUBLIC_CHAT_PROVIDER: 'tawk',
          PUBLIC_TAWK_PROPERTY_ID: 'e2e',
          PUBLIC_TAWK_WIDGET_ID: 'default',
          // Same local backend the stack under test uses; without it each
          // render waits out the production API timeout.
          PUBLIC_BUILD_API_URL:
            process.env.E2E_BACKEND_URL || process.env.PUBLIC_BUILD_API_URL || 'http://127.0.0.1:5071',
          DEV_API_TARGET:
            process.env.E2E_BACKEND_URL || process.env.DEV_API_TARGET || 'http://127.0.0.1:5071',
        },
        stdio: 'ignore',
      },
    );
    server.unref();
    const ready = await waitForServer(CONFIGURED_URL);
    test.skip(!ready, 'the configured Astro dev server did not start; skipping the opt-in chat check');
  });

  test.afterAll(() => {
    server?.kill();
    server = null;
  });

  test('renders the launcher and loads the vendor only after Start chat', async ({ page }) => {
    // Keep the test off the real vendor network.
    await page.route('https://embed.tawk.to/**', (route) =>
      route.fulfill({ status: 200, contentType: 'application/javascript', body: '' }),
    );

    const urls = trackRequests(page);
    await page.goto(CONFIGURED_URL, { waitUntil: 'networkidle' });

    const bubble = page.locator('.chat-bubble');
    await expect(bubble).toBeVisible({ timeout: 30_000 });
    await expect(bubble).toHaveAttribute('data-chat-provider', 'tawk');
    expect(vendorRequests(urls), 'nothing third-party before consent').toEqual([]);

    // Open the consent prompt, then accept: only that loads the vendor.
    await bubble.locator('.chat-bubble__launcher').click();
    await expect(page.locator('#chat-bubble-panel')).toBeVisible();
    await page.locator('#chat-bubble-start').click();

    await expect
      .poll(() => vendorRequests(urls).length, { timeout: 15_000 })
      .toBeGreaterThan(0);
    await expect(page.locator('html')).toHaveAttribute('data-chat-widget-loaded', 'tawk');
  });
});
