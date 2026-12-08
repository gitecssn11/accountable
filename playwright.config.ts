import { defineConfig } from '@playwright/test';
export default defineConfig({ testDir: './e2e', use: { baseURL: 'http://127.0.0.1:5173', browserName: 'chromium', channel: 'chrome' }, webServer: [{ command: 'npm run dev', url: 'http://127.0.0.1:5173', reuseExistingServer: !process.env.CI, timeout: 120000, env: { ACCOUNTABLE_DATABASE_URL: 'sqlite:///./e2e.db' } }] });
