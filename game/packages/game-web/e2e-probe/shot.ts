import { mkdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import type { Locator, Page, TestInfo } from '@playwright/test';

/** Куда класть снимки: вне git, рядом с медиа (ART-10). */
export const PROBE_DIR = resolve(
  process.env.PROBE_DIR ?? join(import.meta.dirname, '../../../../../bunker-media/probes/game_run'),
);

/** Папка этапа (`01`, `03`, …) — создаётся при первом снимке. */
function dir(stage: string) {
  const d = join(PROBE_DIR, stage);
  mkdirSync(d, { recursive: true });
  return d;
}

/** Снимок экрана или его части: `<этап>/<имя>_<экран>.png`. */
export async function shot(
  target: Page | Locator,
  info: TestInfo,
  stage: string,
  name: string,
  clip?: { x: number; y: number; width: number; height: number },
) {
  const path = join(dir(stage), `${name}_${info.project.name}.png`);
  if ('goto' in target) await target.screenshot({ path, clip, animations: 'allow' });
  else await target.screenshot({ path, animations: 'allow' });
  return path;
}

/**
 * Серия кадров движения (раздел 3, п. 4): `count` снимков через `stepMs` — смотреть подряд, нет ли
 * скачков и пропавших деталей. Файлы `<имя>_<экран>_NN.png`.
 */
export async function burst(
  page: Page,
  info: TestInfo,
  stage: string,
  name: string,
  count = 14,
  stepMs = 60,
  clip?: { x: number; y: number; width: number; height: number },
) {
  const d = dir(stage);
  const files: string[] = [];
  for (let k = 0; k < count; k++) {
    const path = join(d, `${name}_${info.project.name}_${String(k).padStart(2, '0')}.png`);
    await page.screenshot({ path, clip, animations: 'allow' });
    files.push(path);
    if (stepMs > 0) await page.waitForTimeout(stepMs);
  }
  return files;
}
