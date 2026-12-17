import { test, expect } from '@playwright/test';
import {
  BACKEND_URL,
  E2E_ADMIN_EMAIL,
  E2E_ADMIN_PASSWORD,
  E2E_ADMIN_USERNAME,
} from '../playwright.config';

test.describe.configure({ mode: 'serial' });

test('Wagtail editors expose slider variants and theme presets', async ({ page }) => {
  if (!E2E_ADMIN_USERNAME || !E2E_ADMIN_EMAIL || !E2E_ADMIN_PASSWORD) {
    test.skip('E2E_ADMIN_USERNAME/EMAIL/PASSWORD not set; skipping credentialed admin content test');
  }

  await page.goto(`${BACKEND_URL}/accounts/login/`, { waitUntil: 'domcontentloaded' });
  await expect(page.getByRole('heading', { name: /access your account/i })).toBeVisible({ timeout: 10000 });
  await page.getByLabel('Email').fill(E2E_ADMIN_EMAIL);
  await page.getByLabel('Password').fill(E2E_ADMIN_PASSWORD);
  await page.getByRole('button', { name: /sign in/i }).click();
  await page.waitForLoadState('networkidle');

  await page.goto(`${BACKEND_URL}/admin/pages/`, { waitUntil: 'domcontentloaded' });
  const editLink = page.getByRole('link', { name: 'Edit', exact: true }).first();
  await expect(editLink).toBeVisible({ timeout: 10000 });
  await editLink.click();
  await page.waitForURL(/\/admin\/pages\/\d+\/edit\//, { timeout: 15000 });
  await expect(page.getByText(/slider variant/i).first()).toBeVisible({ timeout: 10000 });
  await expect(page.getByText(/slider slides per view/i).first()).toBeVisible({ timeout: 10000 });

  await page.goto(`${BACKEND_URL}/admin/settings/pages/sitesettings/`, { waitUntil: 'domcontentloaded' });
  await expect(page.getByText(/theme preset/i).first()).toBeVisible({ timeout: 10000 });
  await expect(page.getByText(/optional primary brand color override/i).first()).toBeVisible({ timeout: 10000 });
});
