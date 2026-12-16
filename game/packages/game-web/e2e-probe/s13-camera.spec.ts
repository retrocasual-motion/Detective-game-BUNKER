import type { Page } from '@playwright/test';
import { expect, must, pressPart, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 13 (VISUAL_RUN): экран камеры 24 (`CAMERA_SCREEN_TASK.md`; ART-108, ART-109). Виды для
 * сверки с образцами `design_ui/pc/`: `S45_cam-play`, `S45_cam-detail`, `S45_cam-zoom`,
 * `S45_cam-index`, `S45_cam-menu` (на модели) и `S43_A-*` (экран отдельно).
 */
/** Прогон без медиа (`MEDIA_DIR` — пустая папка) — в свою папку: на месте снимков серые заглушки. */
const STAGE = process.env.MEDIA_DIR ? '13/nomedia' : '13';
/** Без видеокарты переход камеры идёт секундами. */
const REST_MS = Number(process.env.PROBE_REST ?? 2500);

async function cameraInHands(page: Page) {
  await takeDevice(page, '24');
  await expect(page.getByTestId('held')).toBeVisible();
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /:(full|code)$/, {
    timeout: 60_000,
  });
  await page.waitForTimeout(1500);
}
async function toScreen(page: Page) {
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('camera-view')).toBeVisible();
  await page.waitForTimeout(REST_MS);
}
const press = (page: Page, key: string) => pressPart(page, `camera-${key}`);
function logs(page: Page) {
  const out: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning' || m.type() === 'error') out.push(`${m.type()}: ${m.text()}`);
  });
  page.on('pageerror', (e) => out.push(`pageerror: ${e.message}`));
  return out;
}
/** Только экран камеры — вырезкой, крупно. */
async function lcd(page: Page, info: Parameters<typeof shot>[1], name: string) {
  const b = must(await page.getByTestId('camera-view').boundingBox(), 'экран');
  await shot(page, info, STAGE, `lcd_${name}`, {
    x: b.x - 4,
    y: b.y - 4,
    width: b.width + 8,
    height: b.height + 8,
  });
  await shot(page, info, STAGE, name);
}

test('экраны: просмотр, подробно, без сведений, увеличение, миниатюры, меню', async ({
  page,
}, info) => {
  test.setTimeout(240_000);
  const out = logs(page);
  await cameraInHands(page);
  await shot(page, info, STAGE, 'held');
  await toScreen(page);
  // Кадр 1 — как на образцах.
  await press(page, 'right');
  await page.waitForTimeout(400);
  await lcd(page, info, 'play');
  await press(page, 'up');
  await expect(page.getByTestId('camera-info')).not.toHaveText('');
  await lcd(page, info, 'detail');
  await press(page, 'up');
  await lcd(page, info, 'plain');
  await press(page, 'up');
  await press(page, 't');
  await press(page, 't');
  await page.waitForTimeout(400);
  await lcd(page, info, 'zoom');
  // Рамку «где я» повели вправо вниз.
  const map = must(await page.getByTestId('camera-map').boundingBox(), 'рамка');
  await page.mouse.move(map.x + map.width / 2, map.y + map.height / 2);
  await page.mouse.down();
  await page.mouse.move(map.x + map.width * 0.8, map.y + map.height * 0.75, { steps: 6 });
  await page.mouse.up();
  await page.waitForTimeout(400);
  await lcd(page, info, 'zoom_moved');
  await press(page, 'shutter');
  await press(page, 'home');
  await page.waitForTimeout(300);
  await lcd(page, info, 'index');
  await press(page, 'home');
  await press(page, 'menu');
  await page.waitForTimeout(300);
  await lcd(page, info, 'menu_slideshow');
  await press(page, 'down');
  await press(page, 'down');
  await page.waitForTimeout(300);
  await lcd(page, info, 'menu_settings');
  await press(page, 'right');
  await press(page, 'down');
  await press(page, 'set');
  await page.waitForTimeout(300);
  await lcd(page, info, 'menu_ru_bright');
  await press(page, 'set');
  await press(page, 'up');
  await press(page, 'left');
  await press(page, 'menu');
  // Кадр 2 — карточка-заглушка (или серая с номером).
  await press(page, 'right');
  await page.waitForTimeout(300);
  await lcd(page, info, 'play_2');
  // В руках — тот же экран картинкой на модели.
  await page.keyboard.press('Escape');
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'held_after');
  console.log(`[s13] ${out.length} предупреждений и ошибок:\n${out.join('\n')}`);
});

test('в руках и вплотную — один экран: переход по кадрам, с уменьшенным движением и без', async ({
  page,
}, info) => {
  test.setTimeout(240_000);
  await cameraInHands(page);
  // Кнопка в руках: меню открыто, камера идёт вплотную — на картинке модели то же меню.
  const go = press(page, 'menu');
  await burst(page, info, STAGE, 'to_menu', 14, 60);
  await go;
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'menu_close');
  await page.keyboard.press('Escape');
  await burst(page, info, STAGE, 'back', 14, 60);
  await page.waitForTimeout(REST_MS);
  await page.evaluate(() => localStorage.setItem('bunker.reduceMotion', '1'));
  await page.reload();
  await cameraInHands(page);
  const go2 = page.getByTestId('device-use').click();
  await burst(page, info, STAGE, 'reduce_to_screen', 12, 60);
  await go2;
});

test('лампа погашена: экран камеры светится', async ({ page }, info) => {
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
  await page.waitForTimeout(1500);
  await cameraInHands(page);
  await shot(page, info, STAGE, 'held_lamp_off');
  await toScreen(page);
  await press(page, 'up');
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'detail_lamp_off');
});
