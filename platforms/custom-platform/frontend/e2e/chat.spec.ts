import { expect, test, type Page } from '@playwright/test';

/**
 * Chat surfaces — inbox, course conversation, workspace start, composer.
 *
 * `/chat/` is a Django route mounted before the Wagtail catch-all, so it is
 * reached directly (through the frontend dev proxy). The role matrix from
 * PL-138 covers the two participant identities the course/workspace
 * conversations create: an enrolled learner (student) and the course
 * instructor (teacher).
 */
const USER_EMAIL = process.env.E2E_USER_EMAIL || '';
const USER_PASSWORD = process.env.E2E_USER_PASSWORD || '';
const TEACHER_EMAIL = process.env.E2E_TEACHER_EMAIL || '';
const TEACHER_PASSWORD = process.env.E2E_TEACHER_PASSWORD || '';
const COURSE_SLUG = process.env.E2E_LEARNING_COURSE_SLUG || 'ship-django-products';

if (!USER_EMAIL || !TEACHER_EMAIL) {
  throw new Error('E2E learner/teacher credentials were not provisioned.');
}

async function signIn(page: Page, email: string, password: string) {
  await page.goto('/accounts/login/', { waitUntil: 'domcontentloaded' });
  await page.fill('input[name="login"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL((url) => !url.pathname.startsWith('/accounts/login/'));
}

test('anonymous visitor is sent to sign-in from the chat inbox', async ({ page }) => {
  await page.goto('/chat/', { waitUntil: 'domcontentloaded' });
  await expect(page).toHaveURL(/\/accounts\/login\//);
});

test('learner opens the inbox, starts a course conversation and posts a message', async ({ page }) => {
  await signIn(page, USER_EMAIL, USER_PASSWORD);
  await page.goto('/chat/', { waitUntil: 'domcontentloaded' });
  await expect(page.locator('h1')).toContainText(/inbox/i);

  // The course dossier carries the "Message instructor" entry point for an
  // enrolled learner (course conversation with the instructor).
  await page.goto(`/learning/course/${COURSE_SLUG}/`, { waitUntil: 'domcontentloaded' });
  const messageInstructor = page.getByRole('button', { name: /MESSAGE INSTRUCTOR/i });
  await expect(messageInstructor.first()).toBeVisible();
  await messageInstructor.first().click();

  await expect(page).toHaveURL(/\/chat\/\d+\//, { timeout: 15_000 });
  await expect(page.locator('#chat-composer')).toBeVisible();

  const body = `Playwright chat ${Date.now()}`;
  await page.locator('#chat-body').fill(body);
  await page.getByRole('button', { name: /^SEND/i }).click();

  // The composer posts via HTMX and swaps the thread fragment in place.
  await expect(page.locator('.chat-messages')).toContainText(body, { timeout: 15_000 });
});

test('instructor can upload an attachment and send it with a message', async ({ page }) => {
  await signIn(page, TEACHER_EMAIL, TEACHER_PASSWORD);
  await page.goto(`/learning/course/${COURSE_SLUG}/`, { waitUntil: 'domcontentloaded' });

  // The instructor reaches the thread from the course dossier too (same
  // conversation as the learner's — participants are the two of them).
  await page.getByRole('button', { name: /MESSAGE INSTRUCTOR/i }).first().click();
  await expect(page).toHaveURL(/\/chat\/\d+\//, { timeout: 15_000 });

  await page.setInputFiles('#chat-attachment-input', {
    name: 'handout.txt',
    mimeType: 'text/plain',
    buffer: Buffer.from('attached by the instructor'),
  });

  // The upload swaps an attachment chip into the pending list; the composer
  // then carries its id with the message.
  await expect(page.locator('#chat-attachment-list .chat-attachment').first()).toBeVisible({
    timeout: 15_000,
  });

  const body = `Playwright attachment ${Date.now()}`;
  await page.locator('#chat-body').fill(body);
  await page.getByRole('button', { name: /^SEND/i }).click();

  await expect(page.locator('.chat-messages')).toContainText(body, { timeout: 15_000 });
  await expect(page.locator('.chat-messages')).toContainText('handout.txt');
});

test('inbox lists workspace start points', async ({ page }) => {
  await signIn(page, USER_EMAIL, USER_PASSWORD);
  await page.goto('/chat/', { waitUntil: 'domcontentloaded' });
  const startButtons = page.getByRole('button', { name: /MESSAGE WORKSPACE/i });
  const count = await startButtons.count();
  // A fresh database may have no active workspaces yet; only assert the
  // section renders then, otherwise the buttons must be actionable.
  if (count === 0) {
    await expect(page.locator('body')).toContainText(/WORKSPACES/i);
  } else {
    await expect(startButtons.first()).toBeEnabled();
  }
});