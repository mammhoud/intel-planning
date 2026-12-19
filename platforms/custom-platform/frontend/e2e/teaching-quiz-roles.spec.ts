import { expect, test, type Page } from '@playwright/test';

/**
 * Teaching dashboard, course-description editor and video-moment quizzes —
 * the role × surface matrix from PL-138.
 *
 * Three identities exercise the object-level rule (`course.instructor == user`
 * OR `can(user, "course.manage")`):
 *
 *   learner  (enrolled)   → no teaching dashboard, no edit link, 403 on POST
 *   teacher  (instructor) → dashboard lists the course, edit saves
 *   editor   (Editor role) → dashboard lists every course, edit saves
 *   moderator(Moderator)  → `course.manage` also passes (allowed side)
 *
 * global-setup.ts seeds all four accounts before the workers start.
 */
const USER_EMAIL = process.env.E2E_USER_EMAIL || '';
const USER_PASSWORD = process.env.E2E_USER_PASSWORD || '';
const TEACHER_EMAIL = process.env.E2E_TEACHER_EMAIL || '';
const TEACHER_PASSWORD = process.env.E2E_TEACHER_PASSWORD || '';
const EDITOR_EMAIL = process.env.E2E_EDITOR_EMAIL || '';
const EDITOR_PASSWORD = process.env.E2E_EDITOR_PASSWORD || '';
const MODERATOR_EMAIL = process.env.E2E_MODERATOR_EMAIL || '';
const MODERATOR_PASSWORD = process.env.E2E_MODERATOR_PASSWORD || '';
const COURSE_SLUG = process.env.E2E_LEARNING_COURSE_SLUG || 'ship-django-products';

if (!TEACHER_EMAIL || !EDITOR_EMAIL || !USER_EMAIL) {
  throw new Error('E2E teacher/editor/learner credentials were not provisioned.');
}

async function signIn(page: Page, email: string, password: string) {
  await page.goto('/accounts/login/', { waitUntil: 'domcontentloaded' });
  await page.fill('input[name="login"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL((url) => !url.pathname.startsWith('/accounts/login/'));
}

const DASHBOARD = '/learning/teaching/';
const EDITOR_URL = `/learning/course/${COURSE_SLUG}/edit-description/`;

test('anonymous visitor is redirected to sign-in from the teaching dashboard', async ({ page }) => {
  await page.goto(DASHBOARD, { waitUntil: 'domcontentloaded' });
  await expect(page).toHaveURL(/\/accounts\/login\//);
});

test('enrolled learner cannot reach the teaching dashboard', async ({ page, request }) => {
  await signIn(page, USER_EMAIL, USER_PASSWORD);
  const response = await request.get(DASHBOARD, { maxRedirects: 0 });
  expect(response.status(), 'learner must not open the dashboard').not.toBe(200);
  expect([302, 303]).toContain(response.status());
});

test('enrolled learner cannot edit a course description', async ({ page, request }) => {
  await signIn(page, USER_EMAIL, USER_PASSWORD);
  const forbidden = await request.post(EDITOR_URL, {
    form: { short_description: 'edited by learner' },
    maxRedirects: 0,
  });
  expect(forbidden.status(), 'server must refuse a learner edit').toBe(403);

  await page.goto(EDITOR_URL, { waitUntil: 'domcontentloaded' });
  await expect(page.locator('body')).not.toContainText(/EDUCATION DOSSIER/i);
});

test('course instructor opens the teaching dashboard and saves a description', async ({ page }) => {
  await signIn(page, TEACHER_EMAIL, TEACHER_PASSWORD);
  await page.goto(DASHBOARD, { waitUntil: 'domcontentloaded' });
  await expect(page.locator('h1')).toContainText(/teaching/i);
  await expect(page.getByRole('link', { name: /EDIT DESCRIPTION/i }).first()).toBeVisible();

  await page.goto(EDITOR_URL, { waitUntil: 'domcontentloaded' });
  const shortField = page.locator('textarea[name="short_description"]');
  await expect(shortField).toBeVisible();
  await shortField.fill('Playwright updated short description.');
  await page.getByRole('button', { name: /SAVE DESCRIPTION/i }).click();

  await expect(page).toHaveURL(new RegExp(`/webinars/${COURSE_SLUG}/|/learning/course/`), {
    timeout: 15_000,
  });
  await expect(page.locator('body')).toContainText('Playwright updated short description.');
});

test('Editor manages the course without owning it', async ({ page }) => {
  await signIn(page, EDITOR_EMAIL, EDITOR_PASSWORD);
  await page.goto(DASHBOARD, { waitUntil: 'domcontentloaded' });
  await expect(page.locator('h1')).toContainText(/teaching/i);

  await page.goto(EDITOR_URL, { waitUntil: 'domcontentloaded' });
  await page.locator('textarea[name="short_description"]').fill('Editor managed copy.');
  await page.getByRole('button', { name: /SAVE DESCRIPTION/i }).click();
  await expect(page.locator('body')).toContainText('Editor managed copy.', {
    timeout: 15_000,
  });
});

test('auth status reports the role flags the chrome reads', async ({ page }) => {
  const readStatus = () =>
    page.evaluate(async () => {
      const response = await fetch('/apis/auth/status/', {
        credentials: 'include',
        headers: { Accept: 'application/json' },
      });
      return response.json();
    });

  await signIn(page, USER_EMAIL, USER_PASSWORD);
  const learner = await readStatus();
  expect(learner.authenticated).toBe(true);
  expect(learner.roles).toContain('student');
  expect(learner.can_manage_courses).toBe(false);

  await signIn(page, EDITOR_EMAIL, EDITOR_PASSWORD);
  const editor = await readStatus();
  expect(editor.authenticated).toBe(true);
  expect(editor.roles).toContain('editor');
  expect(editor.can_manage_courses).toBe(true);
});

test('moderator also passes the course.manage gate', async ({ page }) => {
  await signIn(page, MODERATOR_EMAIL, MODERATOR_PASSWORD);
  const response = await page.goto(EDITOR_URL, { waitUntil: 'domcontentloaded' });
  expect(response?.status()).toBe(200);
  await expect(page.locator('textarea[name="short_description"]')).toBeVisible();
});