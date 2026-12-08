import { expect, test } from '@playwright/test';
test('dashboard and primary sections load', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Your sales, in view.' })).toBeVisible();
  await page.getByRole('button', { name: 'Pipeline' }).click();
  await expect(page.getByRole('heading', { name: 'Pipeline' })).toBeVisible();
});
