import { expect, test } from '@playwright/test';
import { BACKEND_URL } from '../playwright.config';

/**
 * Header/footer navigation contract + the blog moderation road.
 *
 * Background: navigation is Wagtail-managed (NavigationMenu/NavigationLink
 * snippets) with a legacy fallback. The seeded menu must render exactly the
 * same links the ``/apis/navigation/`` contract advertises, and the moderation
 * queue must be reachable-but-gated rather than 404. The full
 * submit → pending → approve → published transition is covered end-to-end in
 * ``apps/pages/tests.py::BlogModerationFlowTestCase``; the credentialed test at
 * the bottom repeats it through the browser when a moderator login is supplied.
 */

const MODERATOR_EMAIL = process.env.E2E_MODERATOR_EMAIL || '';
const MODERATOR_PASSWORD = process.env.E2E_MODERATOR_PASSWORD || '';

test('header nav renders every top-level item in the navigation API contract', async ({
  page,
  request,
}) => {
  const response = await request.get('/apis/navigation/');
  expect(response.status()).toBe(200);
  const contract = (await response.json()).nav_items as { label: string }[];
  expect(contract.length).toBeGreaterThan(3);

  await page.goto('/');
  const header = page.locator('header').first();
  for (const item of contract) {
    await expect(header.getByRole('link', { name: item.label, exact: false }).first()).toBeVisible();
  }
});

test('header drops footer-only links and exposes the seeded dropdowns', async ({ page, request }) => {
  const response = await request.get('/apis/navigation/');
  const contract = (await response.json()).nav_items as { label: string; children: unknown[] }[];
  const labels = contract.map((item) => item.label);

  // Footer-only and retired entries never surface in the header response.
  // The awards catalogue was rebranded into the four tool pages; the top-level
  // entry is "Tools" (the /products/ route kept its slug).
  expect(labels).not.toContain('Privacy Policy');
  expect(labels).not.toContain('Products');
  expect(labels).not.toContain('Events');
  expect(labels).not.toContain('Awards');
  expect(labels).toContain('Webinars');
  expect(labels).toContain('Tools');

  // The seed carries the content-tree children (service phases, tool pages).
  const services = contract.find((item) => item.label === 'Services');
  expect(services?.children.length ?? 0).toBeGreaterThan(0);
  const tools = contract.find((item) => item.label === 'Tools');
  expect(tools?.children.length ?? 0).toBeGreaterThan(0);
  expect((tools?.children as { label: string }[]).map((child) => child.label)).toEqual(
    expect.arrayContaining(['Signalroom', 'Runbook', 'Seatmap', 'Debrief']),
  );

  await page.goto('/');
  await expect(page.locator('header').first().getByRole('link', { name: 'Webinars' }).first()).toBeVisible();
  await expect(page.locator('header').first().getByRole('link', { name: 'Tools' }).first()).toBeVisible();
});

test('footer renders the Wagtail-managed link groups', async ({ page }) => {
  await page.goto('/');
  const footer = page.locator('footer').first();
  for (const group of ['Platform', 'Resources', 'Community']) {
    await expect(footer.getByText(group, { exact: true }).first()).toBeVisible();
  }
  await expect(footer.getByRole('link', { name: /GitHub/i }).first()).toBeVisible();
  await expect(footer.getByRole('link', { name: /Privacy Policy/i }).first()).toBeVisible();
});

test('moderation queue is gated for anonymous visitors, not missing', async ({ request }) => {
  // A 403 proves the route is mounted and guarded; a 404 would mean the
  // editorial road silently disappeared.
  const queue = await request.get(`${BACKEND_URL}/components/blog/moderation/`, { maxRedirects: 0 });
  expect(queue.status()).toBe(403);
  const post = await request.post(`${BACKEND_URL}/components/blog/moderation/1/`, {
    form: { action: 'approve' },
    maxRedirects: 0,
  });
  expect([403, 405]).toContain(post.status());
});

test('a moderator can submit and publish an article through the browser', async ({ page }) => {
  // Moderator credentials are provisioned by e2e/global-setup.ts, so this
  // browser approve flow now runs in every full suite execution.

  // Sign in through the real django-allauth form.
  await page.goto('/accounts/login/');
  await page.fill('input[name="login"]', MODERATOR_EMAIL);
  await page.fill('input[name="password"]', MODERATOR_PASSWORD);
  await page.click('button[type="submit"]');

  const title = `E2E moderation note ${Date.now()}`;
  await page.goto('/components/blog/');
  await page.fill('input[name="title"]', title);
  await page.fill('textarea[name="body"]', '<p>Submitted from the Playwright road.</p>');
  await page.click('form[action*="/components/blog/submit/"] button[type="submit"]');

  // The submission lands pending and is visible to the moderator.
  await page.goto('/components/blog/moderation/');
  const row = page.locator(`text=${title}`).first();
  await expect(row).toBeVisible();
  await page.click(`form[action*="/components/blog/moderation/"] button[value="approve"]`);

  // Published → public.
  await page.goto('/components/blog/');
  await expect(page.getByText(title).first()).toBeVisible();
});
