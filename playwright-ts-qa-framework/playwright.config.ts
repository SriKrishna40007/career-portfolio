import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  timeout: 30_000,
  fullyParallel: true,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }], ['junit', { outputFile: 'results/junit.xml' }]],
  use: { trace: 'retain-on-failure', screenshot: 'only-on-failure', video: 'retain-on-failure' },
  projects: [
    { name: 'chromium', testDir: './tests/ui', use: { ...devices['Desktop Chrome'], baseURL: 'https://www.saucedemo.com' } },
    { name: 'mobile-chrome', testDir: './tests/ui', use: { ...devices['Pixel 7'], baseURL: 'https://www.saucedemo.com' } },
    { name: 'api', testDir: './tests/api', use: { baseURL: 'https://restful-booker.herokuapp.com' } },
  ],
});
