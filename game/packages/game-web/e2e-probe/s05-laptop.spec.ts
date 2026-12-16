import type { Page, TestInfo } from '@playwright/test';
import { expect, must, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 5 (VISUAL_RUN): ноутбук 47 — модель в руках. Виды для сверки с кадрами вещи
 * (`bunker-media/probes/3d/47_laptop_web/shots_final`, `send_ltbc_lamp`): в руках, крышка с ярлыком
 * бюро, дно с наклейкой, тачпад с синей линией; крышка, кнопки и переход к экрану — сериями.
 */
const STAGE = '05/laptop';
/** Без видеокарты переход камеры идёт секундами. */
const REST_MS = 5000;

async function laptopUp(page: Page, lampOff = false) {
  if (lampOff) {
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
    await page.waitForTimeout(1500);
  }
  await takeDevice(page, '47');
  await expect(page.getByTestId('held')).toBeVisible();
  const canvas = page.locator('.held canvas');
  await expect(canvas).toHaveAttribute('data-prop', /:(full|code)$/, { timeout: 60_000 });
  await expect(canvas).toHaveAttribute('data-lid', 'open', { timeout: 30_000 });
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
  const v = must(page.viewportSize());
  await page.mouse.click(v.width / 2, v.height / 2, { button: 'right' });
}

const spotAt = async (page: Page, id: string) => {
  const b = must(await page.getByTestId(id).boundingBox(), id);
  return { x: b.x + b.width / 2, y: b.y + b.height / 2 };
};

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
  await shot(page, info, STAGE, `hands_front${tag}`);
  // Сверху: клавиатура и тачпад.
  await turn(page, 0, 110);
  await shot(page, info, STAGE, `hands_top${tag}`);
  await asWas(page);
  await page.waitForTimeout(1200);
  // Сзади: крышка с ярлыком бюро.
  await turn(page, 349);
  await shot(page, info, STAGE, `hands_back${tag}`);
  await asWas(page);
  await page.waitForTimeout(1200);
  // Дном к себе: наклейка.
  await turn(page, 0, -340);
  await shot(page, info, STAGE, `hands_bottom${tag}`);
  await asWas(page);
  await page.waitForTimeout(1200);
}

test('ноутбук 47 в руках: виды, ярлык, наклейка, тачпад', async ({ page }, info) => {
  const out = logs(page);
  await laptopUp(page);
  await views(page, info, '');
  const v = must(page.viewportSize());
  // Тачпад с синей линией — сверху и крупно.
  await turn(page, 0, 110);
  await zoomAt(page, await spotAt(page, 'laptop-pad-l'));
  await shot(page, info, STAGE, 'zoom_pad');
  // Кнопка тачпада под указателем уходит.
  const pad = await spotAt(page, 'laptop-pad-l');
  const clip = {
    x: Math.max(0, pad.x - 320),
    y: Math.max(0, pad.y - 180),
    width: 640,
    height: 360,
  };
  await shot(page, info, STAGE, 'pad_up', clip);
  await page.mouse.move(pad.x, pad.y);
  await page.mouse.down();
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'pad_down', clip);
  await page.mouse.up();
  await page.waitForTimeout(600);
  await asWas(page);
  await page.waitForTimeout(REST_MS / 2);
  // Ярлык бюро на крышке — сзади и крупно.
  await turn(page, 349);
  await zoomAt(page, { x: v.width * 0.6, y: v.height * 0.165 }, 14);
  await shot(page, info, STAGE, 'zoom_label');
  await asWas(page);
  await page.waitForTimeout(REST_MS / 2);
  // Наклейка на дне — крупно, до границы приближения.
  await turn(page, 0, -340);
  await zoomAt(page, await spotAt(page, 'laptop-sticker'));
  await shot(page, info, STAGE, 'zoom_sticker');
  console.log(`консоль (${out.length}):\n${[...new Set(out)].join('\n')}`);
});

test('ноутбук 47: лампа погашена', async ({ page }, info) => {
  await laptopUp(page, true);
  await views(page, info, '_off');
});

test('ноутбук 47: крышка открывается, когда берут в руки, — по кадрам', async ({ page }, info) => {
  // Ход крышки — меньше секунды, без видеокарты в него попадает два-три кадра: время страницы
  // ведём сами, шагами по 60 мс.
  await page.clock.install();
  await takeDevice(page, '47');
  // Остановить время страницы чуть впереди её «сейчас» (пока шёл вызов, время успевает уйти).
  for (let k = 1; ; k++) {
    try {
      await page.clock.pauseAt(new Date((await page.evaluate(() => Date.now())) + 40 * k));
      break;
    } catch (e) {
      if (k > 6) throw e;
    }
  }
  const canvas = page.locator('.held canvas');
  for (let k = 0; k < 400 && !(await canvas.getAttribute('data-lid')); k++) {
    await page.clock.runFor(16);
  }
  await expect(canvas).toHaveAttribute('data-lid', /.+/);
  for (let k = 0; k < 24; k++) {
    await shot(page, info, STAGE, `lid_open_${String(k).padStart(2, '0')}`);
    await page.clock.runFor(60);
  }
  await expect(canvas).toHaveAttribute('data-lid', 'open');
});

test('ноутбук 47: переход «в руки → к экрану» по кадрам, экран вплотную', async ({
  page,
}, info) => {
  await laptopUp(page);
  const at = await spotAt(page, 'device-use');
  await page.mouse.move(at.x, at.y);
  await page.mouse.down();
  await page.mouse.up();
  await burst(page, info, STAGE, 'to_screen', 14, 0);
  await expect(page.getByTestId('laptop-view')).toBeVisible();
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'close_screen');
  await page.keyboard.press('Escape');
  await burst(page, info, STAGE, 'from_screen', 14, 0);
  await page.waitForTimeout(REST_MS / 2);
  await shot(page, info, STAGE, 'hands_after');
});
