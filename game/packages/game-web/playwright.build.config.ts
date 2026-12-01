import { defineConfig, devices } from '@playwright/test';
import { E2E } from './e2e/env.ts';

/**
 * Дымовой прогон против собранной игры (RV-77): та же сборка, что уходит на сервер (`vite build`),
 * сервер — в рабочем режиме (`NODE_ENV=production`: служебных маршрутов нет), без входа (как образ
 * по умолчанию). Основной набор идёт против Vite в режиме разработки и этого не видит.
 */
const port = String(Number(E2E.API_PORT) + 7);
export default defineConfig({
  testDir: './e2e-build',
  globalSetup: './e2e/global-setup.ts',
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [['github'], ['list']] : 'list',
  use: {
    baseURL: `http://localhost:${port}`,
    viewport: { width: 1366, height: 768 },
    trace: 'retain-on-failure',
  },
  projects: [
    {
      name: 'build',
      use: { ...devices['Desktop Chrome'], viewport: { width: 1366, height: 768 } },
    },
  ],
  webServer: {
    command:
      'npx tsx ../content/src/cli.ts && npx vite build --logLevel warn && npx tsx ../api/src/server.ts',
    port: Number(port),
    reuseExistingServer: false,
    timeout: 240_000,
    env: {
      API_PORT: port,
      DATABASE_URL: `postgres://postgres:postgres@localhost:${E2E.PG_PORT}/bunker`,
      NODE_ENV: 'production',
      AUTH: 'off',
      MAIL_TRANSPORT: 'none',
      PUBLIC_URL: `http://localhost:${port}`,
      WEB_DIST: 'packages/game-web/dist',
    },
  },
});
