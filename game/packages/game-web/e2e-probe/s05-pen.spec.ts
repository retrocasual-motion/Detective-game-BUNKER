import type { Page, TestInfo } from '@playwright/test';
import { expect, must, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 5 (VISUAL_RUN): ручка-диктофон 49 — модель в руках. Виды для сверки с кадрами вещи
 * (`bunker-media/probes/3d/49_pen_web/send3`): в руках, клип, флажок, вплотную с плеером; кнопки
 * и лампочка — сериями; лампа комнаты горит и погашена.
 */
const STAGE = '05/pen';

async function penUp(page: Page, lampOff = false) {
  if (lampOff) {
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
    await page.waitForTimeout(1500);
  }
  await takeDevice(page, '49');
  await expect(page.getByTestId('held')).toBeVisible();
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /:(full|code)$/, {
    timeout: 60_000,
  });
  await page.waitForTimeout(1500);
}

async function turn(page: Page, dx: number, dy = 0) {
  const v = must(page.viewportSize());
  const x0 = v.width * 0.5 - 200;
  const y0 = v.height * 0.5 + 230;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  await page.mouse.move(x0 + dx, y0 + dy, { steps: 8 });
  await page.mouse.up();
  await page.waitForTimeout(900);
}

const spotAt = async (page: Page, id: string) => {
  const b = must(await page.getByTestId(id).boundingBox(), id);
  return { x: b.x + b.width / 2, y: b.y + b.height / 2 };
};

function logs(page: Page) {
  const out: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning' || m.type() === 'error') out.push(`${m.type()}: ${m.text()}`);
  });
  return out;
}

async function views(page: Page, info: TestInfo, tag: string) {
  await shot(page, info, STAGE, `hands_front${tag}`);
  await turn(page, 0, -120);
  await shot(page, info, STAGE, `hands_tilt${tag}`);
  await page.keyboard.press('r');
  await turn(page, 349);
  await shot(page, info, STAGE, `hands_back${tag}`);
  await turn(page, -349);
  await turn(page, 120, 60);
  await shot(page, info, STAGE, `hands_turned${tag}`);
  await turn(page, -120, -60);
}

test('ручка 49 в руках: виды, кнопки, лампочка', async ({ page }, info) => {
  const out = logs(page);
  await penUp(page);
  await views(page, info, '');
  const v = must(page.viewportSize());
  // Середина ручки с кнопками — крупно, как есть (вырезка 100 %).
  const play0 = await spotAt(page, 'pen-play');
  await shot(page, info, STAGE, 'hands_keys_crop', {
    x: Math.max(0, play0.x - 320),
    y: Math.max(0, play0.y - 120),
    width: 640,
    height: 240,
  });
  // Вплотную: щелчок по корпусу.
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('pen-view')).toBeVisible();
  await page.waitForTimeout(1500);
  await shot(page, info, STAGE, 'close');
  // Пуск на самой ручке: кнопка уходит, лампочка горит.
  const play = await spotAt(page, 'pen-play');
  const clip = {
    x: Math.max(0, play.x - 320),
    y: Math.max(0, play.y - 110),
    width: 640,
    height: 220,
  };
  await page.mouse.move(play.x, play.y);
  await page.mouse.down();
  await page.waitForTimeout(150);
  await shot(page, info, STAGE, 'key_down', clip);
  await page.mouse.up();
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'playing', clip);
  await shot(page, info, STAGE, 'close_playing');
  // Вперёд: лампочка мигает.
  const next = await spotAt(page, 'pen-next');
  await page.mouse.click(next.x, next.y);
  await burst(page, info, STAGE, 'blink', 12, 40, clip);
  await page.waitForTimeout(600);
  await shot(page, info, STAGE, 'close_next');
  await page.keyboard.press('Escape');
  await page.waitForTimeout(1200);
  await page.mouse.move(v.width / 2, v.height / 2);
  for (let k = 0; k < 20; k++) await page.mouse.wheel(0, -120);
  await page.waitForTimeout(1000);
  await shot(page, info, STAGE, 'zoom_max');
  console.log(`консоль (${out.length}):\n${[...new Set(out)].join('\n')}`);
});

test('ручка 49 в руках: лампа погашена', async ({ page }, info) => {
  await penUp(page, true);
  await views(page, info, '_off');
  await page.getByTestId('device-use').click();
  await page.waitForTimeout(1500);
  await shot(page, info, STAGE, 'close_off');
});

test('ручка 49: переход «в руки → вплотную» по кадрам', async ({ page }, info) => {
  await penUp(page);
  // Щелчок мышью по корпусу (не по кнопке-отметке): кадры идут сразу за нажатием.
  const at = await spotAt(page, 'device-use');
  await page.mouse.move(at.x, at.y);
  await page.mouse.down();
  await page.mouse.up();
  await burst(page, info, STAGE, 'to_close', 14, 0);
  await page.waitForTimeout(800);
  await page.keyboard.press('Escape');
  await burst(page, info, STAGE, 'from_close', 14, 40);
});
