import { expect, test } from '@playwright/test';
import { BACKEND_URL } from '../playwright.config';

/**
 * Webinars — the learning surface (W1). `/webinars/` is the canonical
 * library route: `/courses/` and `/learning/` both 301 into it, on the Astro
 * road and on the Django road. Each session page carries its agenda (modules
 * + lessons), the duration, the instructor, and the replay format note.
 *
 * C9 replay assertion: the library publishes that every session is recorded
 * and the replay is available afterwards — the catalogue states the format and
 * the session page keeps the visitor inside the library.
 */
const LIBRARY_PATH = '/webinars/';
const SESSION_PATH = '/webinars/ship-django-products/';
const SESSION_TITLE = /ship django products/i;
const MODULE_COUNT = 4;
const LESSON_COUNT = 12;

test('retired learning catalogue permanently redirects to the webinar library', async ({ page, request }) => {
  for (const legacy of ['/learning/', '/courses/']) {
    const direct = await request.get(legacy, { maxRedirects: 0 });
    expect(direct.status(), `${legacy} should 301`).toBe(301);
    expect(direct.headers()['location'], `${legacy} should target the library`).toContain('/webinars/');
  }

  await page.goto('/learning/');
  await expect(page).toHaveURL(/\/webinars\/$/);
  await expect(page.locator('#catalog')).toBeVisible();
});

test('library renders sessions that link into the dossier', async ({ page }) => {
  const response = await page.goto(LIBRARY_PATH);
  expect(response?.status()).toBe(200);

  // C9 — the replay format is published where visitors see the catalogue.
  await expect(page.locator('#catalog')).toContainText(/replays/i);

  const cards = page.locator('#catalog a[href^="/webinars/"]');
  await expect(cards.first()).toBeVisible();
  expect(await cards.count()).toBeGreaterThanOrEqual(1);

  const card = cards.first();
  await expect(card.locator('h3')).toContainText(SESSION_TITLE);
  await expect(card).toHaveAttribute('href', /\/webinars\/.+\//);
});

test('session dossier surfaces duration, facts, rating and syllabus', async ({ page }) => {
  const response = await page.goto(SESSION_PATH);
  expect(response?.status()).toBe(200);

  await expect(page.locator('h1.course-hero__title')).toContainText(SESSION_TITLE);
  await expect(page.locator('.sidebar-facts__rating')).toBeVisible();
  await expect(page.locator('.syllabus-accordion__trigger').first()).toBeVisible();

  const modules = page.locator('.syllabus-accordion__item');
  await expect(modules).toHaveCount(MODULE_COUNT);
  const lessons = page.locator('.syllabus-accordion__lesson');
  await expect(lessons).toHaveCount(LESSON_COUNT);

  // The duration is printed with one decimal on both roads (Django renders
  // the DecimalField verbatim: "6.5 hours"), so the text parity gate holds.
  await expect(page.locator('.sidebar-facts')).toContainText('6.5 hours');

  // The accordion is progressive enhancement: the first module starts open.
  const firstTrigger = page.locator('.syllabus-accordion__trigger').first();
  await expect(firstTrigger).toHaveAttribute('aria-expanded', 'true');
  await expect(page.locator('.syllabus-accordion__lesson').first()).toBeVisible();

  // Toggling a module keeps the accessible state in sync (no class-only
  // affordance), and the CTA keeps the visitor inside the library.
  const secondTrigger = page.locator('.syllabus-accordion__trigger').nth(1);
  await expect(secondTrigger).toHaveAttribute('aria-expanded', 'false');
  await secondTrigger.click();
  await expect(secondTrigger).toHaveAttribute('aria-expanded', 'true');
  await expect(page.getByRole('link', { name: /return to the library/i })).toBeVisible();
});

test('session page offers the enrolment affordance', async ({ page }) => {
  await page.goto(SESSION_PATH);
  await expect(page.locator('[data-enroll-add]').first()).toBeVisible();
});

test('lesson reader is auth-gated and redirects to login', async ({ page, request }) => {
  // Anonymous access must NOT render the reader — the backend 302s to login.
  const direct = await request.get(
    `${BACKEND_URL}/learning/course/ship-django-products/lesson/1/`,
    { maxRedirects: 0 },
  );
  expect(direct.status()).toBe(302);
  const location = direct.headers()['location'] || '';
  expect(location).toContain('/accounts/login/');

  // Browser road follows the redirect to the allauth login page.
  await page.goto('/learning/course/ship-django-products/lesson/1/');
  await page.waitForURL(/\/accounts\/login\//, { timeout: 10_000 });
  expect(page.url()).toContain('next=');
});

test('learning API course payload is typed and complete', async ({ request }) => {
  const response = await request.get(`${BACKEND_URL}/apis/courses/`);
  expect(response.status()).toBe(200);
  const body = await response.json();
  expect(Array.isArray(body.courses)).toBe(true);
  expect(body.courses.length).toBeGreaterThanOrEqual(1);

  const first = body.courses[0];
  for (const key of ['slug', 'title', 'price', 'duration_hours', 'difficulty', 'language']) {
    expect(first, `course payload should include ${key}`).toHaveProperty(key);
  }
  for (const key of ['module_count', 'lesson_count', 'is_free', 'is_featured', 'has_certificate', 'href']) {
    expect(first, `course payload should include ${key}`).toHaveProperty(key);
  }
});

test('learning API course search returns filtered results', async ({ request }) => {
  const response = await request.get(
    `${BACKEND_URL}/learning/api/courses/search/?q=Django`,
  );
  expect(response.status()).toBe(200);
  const body = await response.json();
  expect(Array.isArray(body.results)).toBe(true);
  expect(body.results.length).toBeGreaterThanOrEqual(1);

  const first = body.results[0];
  expect(first.title.toLowerCase()).toContain('django');
  expect(first).toHaveProperty('slug');
  expect(first).toHaveProperty('url');
});

test('learning API course search empty query returns no results', async ({ request }) => {
  const response = await request.get(
    `${BACKEND_URL}/learning/api/courses/search/?q=xyznonexistent`,
  );
  expect(response.status()).toBe(200);
  const body = await response.json();
  expect(Array.isArray(body.results)).toBe(true);
  expect(body.results.length).toBe(0);
});

test('learning API course detail returns full dossier shape', async ({ request }) => {
  const response = await request.get(
    `${BACKEND_URL}/learning/api/courses/ship-django-products/`,
  );
  expect(response.status()).toBe(200);
  const body = await response.json();

  for (const key of [
    'id', 'slug', 'title', 'short_description', 'description',
    'duration_hours', 'price', 'difficulty', 'language',
    'is_free', 'is_featured', 'has_certificate',
    'instructor', 'rating', 'reviews_count', 'enrollment_count',
  ]) {
    expect(body, `detail payload should include ${key}`).toHaveProperty(key);
  }

  expect(Array.isArray(body.modules)).toBe(true);
  expect(body.modules.length).toBeGreaterThanOrEqual(1);
  const mod = body.modules[0];
  expect(mod).toHaveProperty('title');
  expect(Array.isArray(mod.lessons)).toBe(true);
  expect(mod.lessons.length).toBeGreaterThanOrEqual(1);
  expect(mod.lessons[0]).toHaveProperty('duration_minutes');

  expect(Array.isArray(body.reviews)).toBe(true);
  expect(body.reviews.length).toBeGreaterThanOrEqual(1);
  expect(body.reviews[0]).toHaveProperty('rating');
  expect(body.reviews[0]).toHaveProperty('comment');
  expect(body.reviews[0]).toHaveProperty('user');
});

test('learning API course detail 404s for unknown slug', async ({ request }) => {
  const response = await request.get(
    `${BACKEND_URL}/learning/api/courses/does-not-exist/`,
  );
  expect(response.status()).toBe(404);
  expect((await response.json()).status).toBe('error');
});