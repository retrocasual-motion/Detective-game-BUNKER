import type { Page, TestInfo } from '@playwright/test';
import { expect, must, partAt, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 5 (VISUAL_RUN): камера 24 — модель в руках. Виды для сверки с кадрами вещи
 * (`bunker-media/probes/3d/24_camera_web/send2`, `send6`, `send7`): объектив и ярлык бюро, задняя
 * сторона с экраном и кнопками, верх; экран вплотную; кнопки и переход — сериями; лампа горит и
 * погашена.
 */
const STAGE = '05/camera';
/** Без видеокарты переход камеры идёт секундами. */
const REST_MS = 4000;

async function cameraUp(page: Page, lampOff = false) {
  if (lampOff) {
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
    await page.waitForTimeout(1500);
  }
  await takeDevice(page, '24');
  await expect(page.getByTestId('held')).toBeVisible();
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /:(full|code)$/, {
    timeout: 60_000,
  });
  await page.waitForTimeout(1500);
}

/** Повернуть вещь протяжкой: с пустого места слева внизу. */
async function turn(page: Page, dx: number, dy = 0) {
  const v = must(page.viewportSize());
  const x0 = v.width * 0.5 - 330;
  const y0 = v.height * 0.5 + 250;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  await page.mouse.move(x0 + dx, y0 + dy, { steps: 8 });
  await page.mouse.up();
  await page.waitForTimeout(1500);
}

/** Правая кнопка — «как было». */
async function asWas(page: Page) {
  await page.mouse.click(60, 300, { button: 'right' });
  await page.waitForTimeout(REST_MS / 2);
}

async function zoomAt(page: Page, at: { x: number; y: number }, steps = 20) {
  await page.mouse.move(at.x, at.y);
  for (let k = 0; k < steps; k++) {
    await page.mouse.wheel(0, -120);
    await page.waitForTimeout(60);
  }
  await page.waitForTimeout(REST_MS / 2);
}

function logs(page: Page) {
  const out: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning' || m.type() === 'error') out.push(`${m.type()}: ${m.text()}`);
  });
  return out;
}

async function views(page: Page, info: TestInfo, tag: string) {
  await shot(page, info, STAGE, `hands_back${tag}`);
  await turn(page, 349);
  await shot(page, info, STAGE, `hands_front${tag}`);
  await asWas(page);
  await turn(page, 130, 0);
  await shot(page, info, STAGE, `hands_side${tag}`);
  await asWas(page);
  await turn(page, 0, 120);
  await shot(page, info, STAGE, `hands_top${tag}`);
  await asWas(page);
  await turn(page, 0, -120);
  await shot(page, info, STAGE, `hands_bottom${tag}`);
  await asWas(page);
}

test('камера 24 в руках: виды, кнопки, ярлык', async ({ page }, info) => {
  test.setTimeout(360_000);
  const out = logs(page);
  await cameraUp(page);
  await views(page, info, '');
  const v = must(page.viewportSize());
  // Блок кнопок — крупно, до границы приближения.
  await zoomAt(page, await partAt(page, 'camera-set'));
  await shot(page, info, STAGE, 'zoom_keys');
  const key = await partAt(page, 'camera-menu');
  const clip = {
    x: Math.max(0, key.x - 320),
    y: Math.max(0, key.y - 180),
    width: 640,
    height: 360,
  };
  await shot(page, info, STAGE, 'key_up', clip);
  await page.mouse.move(key.x, key.y);
  await page.mouse.down();
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'key_down', clip);
  // Повели — кнопка отпущена, вещь поворачивается.
  await page.mouse.move(key.x + 40, key.y, { steps: 4 });
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'key_drag', clip);
  await page.mouse.up();
  await page.waitForTimeout(500);
  await asWas(page);
  // Кольцо стрелок и рычажок: наклон в сторону нажатия.
  for (const k of ['left', 'up', 'right', 'down', 'w', 't'] as const) {
    const at = await partAt(page, `camera-${k}`);
    await page.mouse.move(at.x, at.y);
    await page.mouse.down();
    await page.waitForTimeout(350);
    await shot(page, info, STAGE, `pad_${k}`, {
      x: Math.max(0, at.x - 320),
      y: Math.max(0, at.y - 180),
      width: 640,
      height: 360,
    });
    // Отпустить, не нажимая: увести с кнопки.
    await page.mouse.move(at.x + 60, at.y + 60, { steps: 3 });
    await page.mouse.up();
    await page.waitForTimeout(250);
    await asWas(page);
  }
  // Сторона объектива: ярлык бюро и кольцо — крупно.
  await turn(page, 349);
  await zoomAt(page, { x: v.width / 2 - 110, y: v.height / 2 + 20 });
  await shot(page, info, STAGE, 'zoom_label');
  await asWas(page);
  await turn(page, 349);
  await zoomAt(page, { x: v.width / 2 + 60, y: v.height / 2 });
  await shot(page, info, STAGE, 'zoom_lens');
  await asWas(page);
  // Верх: спуск, питание, диск.
  await turn(page, 0, 160);
  await zoomAt(page, { x: v.width / 2, y: v.height / 2 }, 14);
  await shot(page, info, STAGE, 'zoom_top');
  console.log(`консоль (${out.length}):\n${[...new Set(out)].join('\n')}`);
});

test('камера 24: лампа погашена', async ({ page }, info) => {
  await cameraUp(page, true);
  await views(page, info, '_off');
  await page.getByTestId('device-use').click();
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'close_off');
});

test('камера 24: переход «в руки → к экрану» по кадрам, экран и кнопки вплотную', async ({
  page,
}, info) => {
  await cameraUp(page);
  const at = await partAt(page, 'device-use');
  await page.mouse.move(at.x, at.y);
  await page.mouse.down();
  await page.mouse.up();
  await burst(page, info, STAGE, 'to_screen', 14, 0);
  await expect(page.getByTestId('camera-view')).toBeVisible();
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'close_frame');
  // Кнопка на корпусе вплотную: MENU уходит под указателем, меню открыто.
  const menu = await partAt(page, 'camera-menu');
  await page.mouse.move(menu.x, menu.y);
  await page.mouse.down();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'close_menu_down');
  await page.mouse.up();
  await page.waitForTimeout(800);
  await shot(page, info, STAGE, 'close_menu');
  await page.mouse.click(menu.x, menu.y);
  // «Домой» — таблица; T — крупно; DISP — время.
  const home = await partAt(page, 'camera-home');
  await page.mouse.click(home.x, home.y);
  await page.waitForTimeout(800);
  await shot(page, info, STAGE, 'close_index');
  await page.mouse.click(home.x, home.y);
  const tele = await partAt(page, 'camera-t');
  await page.mouse.click(tele.x, tele.y);
  await page.waitForTimeout(1200);
  await shot(page, info, STAGE, 'close_zoom');
  const wide = await partAt(page, 'camera-w');
  await page.mouse.click(wide.x, wide.y);
  const up = await partAt(page, 'camera-up');
  await page.mouse.click(up.x, up.y);
  await page.waitForTimeout(1200);
  await shot(page, info, STAGE, 'close_disp');
  // Питание — с клавиатуры (кнопка сверху): экран гаснет.
  await page.getByTestId('camera-power').focus();
  await page.keyboard.press('Enter');
  await page.waitForTimeout(800);
  await shot(page, info, STAGE, 'close_power_off');
  await page.keyboard.press('Enter');
  await page.waitForTimeout(800);
  await page.keyboard.press('Escape');
  await burst(page, info, STAGE, 'from_screen', 14, 0);
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'hands_after');
});
