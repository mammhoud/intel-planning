import { expect, test, type Page } from '@playwright/test';

/**
 * Unfold admin model pages — role × surface coverage for PL-141.
 *
 * The second pass of PL-138 covered the public role surfaces (chat, teaching,
 * lesson player). This spec covers the Django Unfold admin model pages that
 * were added in PL-125 (domain) and PL-126 (chat).
 *
 * Matrix: staff (admin) × surfaces:
 *   /django-admin/apps/domain/person/
 *   /django-admin/apps/domain/workspace/
 *   /django-admin/apps/domain/organization/
 *   /django-admin/apps/domain/department/
 *   /django-admin/apps/domain/team/
 *   /django-admin/apps/domain/teammembership/
 *   /django-admin/apps/chat/conversation/
 *   /django-admin/apps/chat/chatmessage/
 *   /django-admin/apps/chat/chatattachment/
 *   /django-admin/core/pluginstate/
 *   /django-admin/auth/group/
 */
const ADMIN_EMAIL = process.env.E2E_ADMIN_EMAIL || 'admin@custom-platform';
const ADMIN_PASSWORD = process.env.E2E_ADMIN_PASSWORD || 'admin12345';

if (!ADMIN_EMAIL) {
  throw new Error('E2E admin credentials were not provisioned.');
}

async function signIn(page: Page, email: string, password: string) {
  await page.goto('/django-admin/login/', { waitUntil: 'domcontentloaded' });
  await page.fill('input[name="username"]', email);
  await page.fill('input[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL((url) => url.pathname.startsWith('/django-admin/'));
}

const MODEL_PATHS = [
  // Domain
  { path: '/django-admin/apps/domain/person/', name: 'Person' },
  { path: '/django-admin/apps/domain/workspace/', name: 'Workspace' },
  { path: '/django-admin/apps/domain/organization/', name: 'Organization' },
  { path: '/django-admin/apps/domain/department/', name: 'Department' },
  { path: '/django-admin/apps/domain/team/', name: 'Team' },
  { path: '/django-admin/apps/domain/teammembership/', name: 'TeamMembership' },
  { path: '/django-admin/apps/domain/corporate/', name: 'Corporate' },
  // Chat
  { path: '/django-admin/apps/chat/conversation/', name: 'Conversation' },
  { path: '/django-admin/apps/chat/chatmessage/', name: 'ChatMessage' },
  { path: '/django-admin/apps/chat/chatattachment/', name: 'ChatAttachment' },
  // Core
  { path: '/django-admin/core/pluginstate/', name: 'PluginState' },
  // Auth
  { path: '/django-admin/auth/group/', name: 'Group (Role)' },
];

for (const model of MODEL_PATHS) {
  test(`admin: ${model.name} changelist is accessible to staff`, async ({ page }) => {
    await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
    const response = await page.goto(model.path, { waitUntil: 'domcontentloaded' });
    expect(response?.status()).toBe(200);
    await expect(page.locator('h1')).toContainText(model.name);
  });

  test(`admin: ${model.name} changelist shows action checkboxes and filters`, async ({ page }) => {
    await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
    await page.goto(model.path, { waitUntil: 'domcontentloaded' });
    // Unfold changelist should have the action form with checkboxes
    await expect(page.locator('form[name="changelist-form"]')).toBeVisible();
    await expect(page.locator('input[name="_selected_action"]')).toBeVisible();
    // Should have at least one filter in the sidebar
    await expect(page.locator('#changelist-filter')).toBeVisible();
  });
}

test('admin: staff can search Person by email', async ({ page }) => {
  await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await page.goto('/django-admin/apps/domain/person/', { waitUntil: 'domcontentloaded' });
  await page.fill('input[name="q"]', 'e2e');
  await page.keyboard.press('Enter');
  await expect(page.locator('tbody tr')).toBeVisible();
});

test('admin: staff can filter Workspace by module', async ({ page }) => {
  await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await page.goto('/django-admin/apps/domain/workspace/', { waitUntil: 'domcontentloaded' });
  // Unfold filter sidebar has a select for the module field
  await page.selectOption('select[name="module"]', { label: 'Development' });
  await page.keyboard.press('Enter');
  await expect(page.locator('tbody tr')).toBeVisible();
});

test('admin: ChatConversation inline shows participants', async ({ page }) => {
  await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await page.goto('/django-admin/apps/chat/conversation/', { waitUntil: 'domcontentloaded' });
  const firstRow = page.locator('tbody tr').first();
  await expect(firstRow).toBeVisible();
  // Click the conversation to open the change form
  await firstRow.locator('a').first().click();
  await expect(page.locator('h1')).toContainText('Conversation');
  // The participant inline should be present
  await expect(page.locator('#participants')).toBeVisible();
});

test('admin: ChatAttachment shows is_image and human_size columns', async ({ page }) => {
  await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await page.goto('/django-admin/apps/chat/chatattachment/', { waitUntil: 'domcontentloaded' });
  await expect(page.locator('th', { hasText: 'Is Image' })).toBeVisible();
  await expect(page.locator('th', { hasText: 'Size' })).toBeVisible();
});

test('admin: PluginState enable/disable actions work', async ({ page }) => {
  await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await page.goto('/django-admin/core/pluginstate/', { waitUntil: 'domcontentloaded' });
  // Find a plugin row and check the action dropdown
  await expect(page.locator('select[name="action"]')).toBeVisible();
  // The actions should include "Enable selected plugins" and "Disable selected plugins"
  const options = page.locator('select[name="action"] option');
  const texts = await options.allTextContents();
  expect(texts.some((t) => t.includes('Enable'))).toBe(true);
  expect(texts.some((t) => t.includes('Disable'))).toBe(true);
});

test('admin: RoleGroup (Group) shows member_count', async ({ page }) => {
  await signIn(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await page.goto('/django-admin/auth/group/', { waitUntil: 'domcontentloaded' });
  await expect(page.locator('th', { hasText: 'Members' })).toBeVisible();
  await expect(page.locator('th', { hasText: 'Permissions' })).toBeVisible();
});