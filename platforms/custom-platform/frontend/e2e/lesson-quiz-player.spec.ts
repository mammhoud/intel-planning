import { expect, test, type Page } from '@playwright/test';

/**
 * Lesson reader + video-moment quizzes — the player surface from PL-129.
 *
 * The reader is only reachable for an entitled (verified) learner; without an
 * enrollment the course dossier is served instead. The quiz panel is
 * server-rendered and progressive-enhanced by `learning-video.js`, so the
 * assertions below hold with and without JS.
 */
const USER_EMAIL = process.env.E2E_USER_EMAIL || '';
const USER_PASSWORD = process.env.E2E_USER_PASSWORD || '';
const TEACHER_EMAIL = process.env.E2E_TEACHER_EMAIL || '';
const TEACHER_PASSWORD = process.env.E2E_TEACHER_PASSWORD || '';
const COURSE_SLUG = process.env.E2E_LEARNING_COURSE_SLUG || 'ship-django-products';

if (!USER_EMAIL) {
  throw new Error('E2E learner credentials were not provisioned.');
}

async function signIn(page: Page, email: string, password: string) {
  await page.goto('/accounts/login/', { waitUntil: 'domcontentloaded' });
  await page.fill('input[name="login"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL((url) => !url.pathname.startsWith('/accounts/login/'));
}

async function openFirstLesson(page: Page) {
  await page.goto(`/learning/course/${COURSE_SLUG}/watch/`, {
    waitUntil: 'domcontentloaded',
  });
  await expect(page).toHaveURL(/\/learning\/course\/[^/]+\/lesson\/\d+\//, {
    timeout: 15_000,
  });
}

test('anonymous visitor cannot open the lesson reader', async ({ page }) => {
  await page.goto(`/learning/course/${COURSE_SLUG}/watch/`, {
    waitUntil: 'domcontentloaded',
  });
  await expect(page).toHaveURL(/\/accounts\/login\//);
});

test('entitled learner sees the video, the quiz marker and the quiz panel', async ({ page }) => {
  await signIn(page, USER_EMAIL, USER_PASSWORD);
  await openFirstLesson(page);

  // The seeded flagship course carries video-moment quizzes only after
  // `seed_learning`; the reader always renders the player shell and the
  // instructor/management actions.
  await expect(page.locator('.learning-video').first()).toBeVisible();
  await expect(page.getByRole('button', { name: /MESSAGE INSTRUCTOR/i })).toBeVisible();

  const markers = page.locator('[data-quiz-marker]');
  const quizzes = page.locator('.learning-quiz');
  if ((await markers.count()) > 0) {
    // A moment-triggered quiz is collapsed until its moment (or the marker is
    // clicked); the marker opens it without playing the video.
    await markers.first().click();
    await expect(quizzes.first()).toBeVisible();
    await expect(quizzes.first().locator('form')).toBeVisible();

    // Submitting the answer grades it and swaps the result fragment in place.
    await quizzes.first().locator('input[type="radio"]').first().check();
    await quizzes.first().getByRole('button', { name: /SUBMIT ANSWER/i }).click();
    await expect(page.locator('.learning-quiz__results')).toBeVisible({ timeout: 15_000 });
  } else {
    await expect(page.locator('#lesson-quiz-data')).toBeAttached();
  }
});

test('instructor sees the edit-description action on the lesson reader', async ({ page }) => {
  await signIn(page, TEACHER_EMAIL, TEACHER_PASSWORD);
  await openFirstLesson(page);
  await expect(page.getByRole('link', { name: /EDIT DESCRIPTION/i })).toBeVisible();
});

test('lesson reader renders the transcript when the lesson has one', async ({ page }) => {
  await signIn(page, USER_EMAIL, USER_PASSWORD);
  await openFirstLesson(page);
  const transcript = page.locator('.learning-transcript');
  if ((await transcript.count()) > 0) {
    await expect(transcript.first()).toContainText(/./);
  } else {
    await expect(page.locator('.learning-video').first()).toBeVisible();
  }
});