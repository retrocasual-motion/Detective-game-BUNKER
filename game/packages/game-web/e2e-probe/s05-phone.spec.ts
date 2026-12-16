import type { Page, TestInfo } from '@playwright/test';
import { expect, must, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 5 (VISUAL_RUN): телефон 48 — модель в руках. Виды для сверки с кадрами вещи
 * (`bunker-media/probes/3d/48_phone_web/shots`, `send_pgb2`): перед, спинка с ярлыком бюро, бок,
 * кнопки под экраном; экран вплотную; кнопки и переход — сериями; лампа горит и погашена.
 */
const STAGE = '05/phone';
/** Без видеокарты переход камеры идёт секундами. */
const REST_MS = 4000;

async function phoneUp(page: Page, lampOff = false) {
  if (lampOff) {
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
    await page.waitForTimeout(1500);
  }
  await takeDevice(page, '48');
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
  await turn(page, 349);
  await shot(page, info, STAGE, `hands_back${tag}`);
  await asWas(page);
  await turn(page, 130, 0);
  await shot(page, info, STAGE, `hands_side${tag}`);
  await asWas(page);
  await turn(page, 0, 120);
  await shot(page, info, STAGE, `hands_top${tag}`);
  await asWas(page);
}

test('телефон 48 в руках: виды, кнопки, ярлык', async ({ page }, info) => {
  const out = logs(page);
  await phoneUp(page);
  await views(page, info, '');
  const v = must(page.viewportSize());
  // Кнопки под экраном — крупно, до границы приближения.
  await zoomAt(page, await spotAt(page, 'phone-home-btn'));
  await shot(page, info, STAGE, 'zoom_keys');
  const key = await spotAt(page, 'phone-call-btn');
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
  await page.mouse.up();
  await page.waitForTimeout(500);
  await asWas(page);
  // Спинка: ярлык бюро и накладка камеры — крупно.
  await turn(page, 349);
  await zoomAt(page, { x: v.width / 2, y: v.height / 2 + 60 });
  await shot(page, info, STAGE, 'zoom_label');
  await asWas(page);
  await turn(page, 349);
  await zoomAt(page, { x: v.width / 2 - 20, y: v.height / 2 - 150 });
  await shot(page, info, STAGE, 'zoom_camera');
  console.log(`консоль (${out.length}):\n${[...new Set(out)].join('\n')}`);
});

test('телефон 48: лампа погашена', async ({ page }, info) => {
  await phoneUp(page, true);
  await views(page, info, '_off');
  await page.getByTestId('device-use').click();
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'close_off');
});

test('телефон 48: переход «в руки → к экрану» по кадрам, экран и кнопки вплотную', async ({
  page,
}, info) => {
  await phoneUp(page);
  const at = await spotAt(page, 'device-use');
  await page.mouse.move(at.x + 30, at.y - 60);
  await page.mouse.down();
  await page.mouse.up();
  await burst(page, info, STAGE, 'to_screen', 14, 0);
  await expect(page.getByTestId('phone-view')).toBeVisible();
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'close_lock');
  for (const d of '0110') await page.getByTestId(`phone-key-${d}`).click();
  await expect(page.getByTestId('phone-home')).toBeVisible();
  await page.waitForTimeout(800);
  await shot(page, info, STAGE, 'close_home');
  // Зелёная кнопка на корпусе — журнал звонков.
  const call = await spotAt(page, 'phone-call-btn');
  await page.mouse.move(call.x, call.y);
  await page.mouse.down();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'close_call_down');
  await page.mouse.up();
  await burst(page, info, STAGE, 'recents_open', 12, 0);
  await page.waitForTimeout(800);
  await shot(page, info, STAGE, 'close_recents');
  await page.keyboard.press('Escape');
  await burst(page, info, STAGE, 'from_screen', 14, 0);
});
