import type { Page } from '@playwright/test';
import { expect, must, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 5 (VISUAL_RUN): стойка радиопоста 50 — модель в руках. Виды для сверки с кадрами вещи
 * (`bunker-media/probes/3d/50_radiopost_web/send5` — перед, `send2` — зад): в руках, сзади, сверху;
 * вплотную к приёмнику, регистратору, табличке, ярлыку; ручка, клавиши, антенна — сериями; лампа
 * комнаты горит и погашена.
 */
const STAGE = '05/radio';

async function radioUp(page: Page, lampOff = false) {
  if (lampOff) {
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
    await page.waitForTimeout(1500);
  }
  await takeDevice(page, '50');
  await expect(page.getByTestId('held')).toBeVisible();
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /:(full|code)$/, {
    timeout: 90_000,
  });
  await page.waitForTimeout(1500);
}

async function turn(page: Page, dx: number, dy = 0) {
  const v = must(page.viewportSize());
  // Берём за пустое место слева внизу от стойки — не за ручку и не за клавишу.
  const x0 = v.width * 0.12;
  const y0 = v.height * 0.8;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  await page.mouse.move(x0 + dx, y0 + dy, { steps: 8 });
  await page.mouse.up();
  await page.waitForTimeout(REST_MS / 2);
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

/**
 * Дождаться, пока камера и стойка встанут. Без видеокарты кадр этой вещи идёт полсекунды, а шаг
 * движения за кадр ограничен — переход, который у игрока занимает 0,4 с, здесь тянется секунды.
 */
const REST_MS = 8000;

async function closeUp(page: Page, id: string, part: string) {
  await page.getByTestId(id).press('Enter');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', part);
  await page.waitForTimeout(REST_MS);
}

async function back(page: Page) {
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await page.waitForTimeout(REST_MS);
}

test('стойка 50 в руках: виды и части вплотную', async ({ page }, info) => {
  test.setTimeout(420_000);
  const out = logs(page);
  await radioUp(page);
  await shot(page, info, STAGE, 'hands_front');
  await turn(page, 349);
  await shot(page, info, STAGE, 'hands_back');
  await turn(page, -349);
  await turn(page, 0, 150);
  await shot(page, info, STAGE, 'hands_top');
  await page.mouse.click(must(page.viewportSize()).width * 0.12, 600, { button: 'right' });
  await page.waitForTimeout(REST_MS / 2);
  await turn(page, -120);
  await shot(page, info, STAGE, 'hands_left');
  await page.mouse.click(must(page.viewportSize()).width * 0.12, 600, { button: 'right' });
  await page.waitForTimeout(REST_MS / 2);
  // Колесом — до границы приближения, у шкалы приёмника.
  const rx = await spotAt(page, 'radio-receiver');
  await page.mouse.move(rx.x, rx.y);
  for (let k = 0; k < 24; k++) await page.mouse.wheel(0, -120);
  await page.waitForTimeout(1000);
  await shot(page, info, STAGE, 'zoom_max_scale');
  await page.mouse.click(must(page.viewportSize()).width * 0.02, 700, { button: 'right' });
  await page.waitForTimeout(REST_MS / 2);

  await closeUp(page, 'radio-receiver', 'receiver');
  await shot(page, info, STAGE, 'close_receiver');
  await back(page);
  await closeUp(page, 'device-use', 'recorder');
  await shot(page, info, STAGE, 'close_recorder');
  await back(page);
  await closeUp(page, 'radio-plate', 'plate');
  await shot(page, info, STAGE, 'close_plate');
  await back(page);
  await closeUp(page, 'radio-label', 'label');
  await shot(page, info, STAGE, 'close_label');
  await back(page);
  console.log(`консоль (${out.length}):\n${[...new Set(out)].join('\n')}`);
});

test('стойка 50: ручка, переключатель, клавиши, антенна — по кадрам', async ({ page }, info) => {
  test.setTimeout(420_000);
  await radioUp(page);
  // Антенна складывается (0,7 с).
  await page.getByTestId('radio-antenna').press('Enter');
  await burst(page, info, STAGE, 'antenna_fold', 12, 40);
  await page.waitForTimeout(REST_MS / 2);
  await shot(page, info, STAGE, 'antenna_folded');
  await page.getByTestId('radio-antenna').press('Enter');
  await page.waitForTimeout(1200);

  // Приёмник: ручку ведут по кругу — полтора оборота, стрелка идёт вправо.
  await closeUp(page, 'radio-receiver', 'receiver');
  const knob = await spotAt(page, 'radio-knob');
  const clip = {
    x: 0,
    y: Math.max(0, knob.y - 330),
    width: must(page.viewportSize()).width,
    height: 480,
  };
  const r = 24;
  await page.mouse.move(knob.x + r, knob.y);
  await page.mouse.down();
  for (let k = 1; k <= 12; k++) {
    const a = (k / 12) * Math.PI * 3;
    await page.mouse.move(knob.x + r * Math.cos(a), knob.y + r * Math.sin(a), { steps: 3 });
    await shot(page, info, STAGE, `knob_${String(k).padStart(2, '0')}`, clip);
  }
  await page.mouse.up();
  // Переключатель: щелчок — рычажок перекидывается (0,11 с).
  const sw = await spotAt(page, 'radio-switch');
  const swClip = { x: Math.max(0, sw.x - 130), y: Math.max(0, sw.y - 90), width: 260, height: 180 };
  await shot(page, info, STAGE, 'switch_search', swClip);
  await page.mouse.click(sw.x, sw.y);
  await burst(page, info, STAGE, 'switch', 6, 0, swClip);
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'switch_manual', swClip);
  await back(page);

  // Регистратор: клавиша уходит и возвращается; пуск — экран идёт.
  await closeUp(page, 'device-use', 'recorder');
  const play = await spotAt(page, 'radio-play');
  const keyClip = {
    x: Math.max(0, play.x - 260),
    y: Math.max(0, play.y - 110),
    width: 640,
    height: 220,
  };
  await shot(page, info, STAGE, 'key_up', keyClip);
  await page.mouse.move(play.x, play.y);
  await page.mouse.down();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'key_down', keyClip);
  await page.mouse.up();
  await page.waitForTimeout(2500);
  await shot(page, info, STAGE, 'close_recorder_playing');
  await page.mouse.click(play.x, play.y);
  const next = await spotAt(page, 'radio-next');
  await page.mouse.click(next.x, next.y);
  await page.waitForTimeout(700);
  await shot(page, info, STAGE, 'close_recorder_next');
});

test('стойка 50: лампа погашена', async ({ page }, info) => {
  await radioUp(page, true);
  await shot(page, info, STAGE, 'hands_front_off');
  await closeUp(page, 'radio-receiver', 'receiver');
  await shot(page, info, STAGE, 'close_receiver_off');
  await back(page);
  await closeUp(page, 'device-use', 'recorder');
  await shot(page, info, STAGE, 'close_recorder_off');
});

test('стойка 50: переход «в руки → к регистратору» по кадрам', async ({ page }, info) => {
  await radioUp(page);
  const at = await spotAt(page, 'device-use');
  await page.mouse.move(at.x, at.y);
  await page.mouse.down();
  await page.mouse.up();
  await burst(page, info, STAGE, 'to_recorder', 14, 0);
  await page.waitForTimeout(800);
  await page.keyboard.press('Escape');
  await burst(page, info, STAGE, 'from_recorder', 14, 0);
});
