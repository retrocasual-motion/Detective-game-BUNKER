import { defineConfig, devices } from '@playwright/test';
import base from './playwright.config.ts';

/**
 * Снимки для сверки глазами (прогон «вид игры», `vscode-tasks/VISUAL_RUN.md`, раздел 3): тот же
 * экземпляр, что у e2e (своя база и порты), два экрана — 1366×768 и 1920×1080, анимации как у игрока.
 * В обычный `pnpm e2e` не входит: `npx playwright test -c playwright.probe.config.ts [файл]`.
 * Снимки — вне git: `PROBE_DIR` (по умолчанию `bunker-media/probes/game_run`), см. `e2e-probe/shot.ts`.
 * `PROBE_GPU=1` — отрисовка на видеокарте машины (замеры скорости); без него — программная, как в CI.
 */
const gpu =
  process.env.PROBE_GPU === '1'
    ? { launchOptions: { args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] } }
    : {};

export default defineConfig({
  ...base,
  testDir: './e2e-probe',
  retries: 0,
  reporter: 'list',
  timeout: 180_000,
  projects: [
    {
      name: '1366',
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 1366, height: 768 },
        reducedMotion: 'no-preference',
        ...gpu,
      },
    },
    {
      name: '1920',
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 1920, height: 1080 },
        reducedMotion: 'no-preference',
        ...gpu,
      },
    },
  ],
});
