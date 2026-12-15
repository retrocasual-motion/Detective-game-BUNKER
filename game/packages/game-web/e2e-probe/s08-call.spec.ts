import type { Page, TestInfo } from '@playwright/test';
import { deskSettled, expect, must, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/**
 * Этап 8 (VISUAL_RUN): звонок без звука (ART-118, RG-D) — лампа вызова на телефоне в такт звону,
 * красный отсвет у нижнего края справа, дрожь трубки. Виды для сверки с образцами
 * `design_ui/call/RG-D_*`: стол, телефон крупно, стена, лист, вещь в руках, компьютер — вспышка и
 * пауза; серии по времени (часы страницы стоят, шаг задаёт проба).
 */
const STAGE = '08';
test.use({ sealed: true, staged: true });

interface Live {
  ring: number;
  shake?: number;
}
const live = (page: Page) =>
  page.evaluate(() => (window as unknown as { __roomLive: () => Live }).__roomLive());
const play = (page: Page, ms: number) =>
  page.evaluate((t) => (window as unknown as { __play: (ms: number) => void }).__play(t), ms);

async function lampOff(page: Page) {
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off', { timeout: 60_000 });
  await page.waitForTimeout(800);
}

/** Звонок дежурного; дальше часы страницы стоят — время идёт шагами пробы. */
async function ringUp(page: Page) {
  await page.clock.install();
  await play(page, 41 * 60_000);
  await expect(page.getByTestId('dp-lcd')).toContainText('Входящий вызов');
  for (let k = 1; ; k++) {
    try {
      await page.clock.pauseAt(new Date((await page.evaluate(() => Date.now())) + 40 * k));
      break;
    } catch (e) {
      if (k > 6) throw e;
    }
  }
}

const run = async (page: Page, ms: number) => {
  for (let t = 0; t < ms; t += 50) await page.clock.runFor(50);
  await page.waitForTimeout(60);
};

/** До вспышки (лампа в полную силу) или до паузы (погасла). */
async function toBeat(page: Page, want: 'lit' | 'dark') {
  for (let k = 0; k < 100; k++) {
    const v = (await live(page)).ring;
    if (want === 'lit' ? v === 1 : v === 0) {
      // Немного вглубь полки: кадр не на самой границе.
      await run(page, 200);
      return;
    }
    await page.clock.runFor(50);
    await page.waitForTimeout(15);
  }
  throw new Error(`лампа вызова не дошла до «${want}»`);
}

async function pair(page: Page, info: TestInfo, name: string) {
  await toBeat(page, 'lit');
  await shot(page, info, STAGE, `${name}_lit`);
  await toBeat(page, 'dark');
  await shot(page, info, STAGE, `${name}_dark`);
}

for (const lamp of ['on', 'off'] as const) {
  const tag = lamp === 'off' ? '_off' : '';
  test(`стол и телефон крупно: вспышка и пауза (лампа ${lamp})`, async ({ page }, info) => {
    if (lamp === 'off') await lampOff(page);
    await ringUp(page);
    await pair(page, info, `desk${tag}`);
    await page.getByTestId('desk-phone').click();
    await run(page, 1000);
    await pair(page, info, `phone${tag}`);
  });

  test(`стена и лист: отсвет у края (лампа ${lamp})`, async ({ page }, info) => {
    if (lamp === 'off') await lampOff(page);
    await deskSettled(page);
    const pt = must(
      await page.evaluate(
        () =>
          (
            window as unknown as { __desk?: { grab(id: string): { x: number; y: number } | null } }
          ).__desk?.grab('01') ?? null,
      ),
      'точка стартовой стопки',
    );
    await ringUp(page);
    await page.keyboard.press('ArrowUp');
    await run(page, 900);
    await pair(page, info, `wall${tag}`);
    // Лист со стола: верхний из стартовой стопки.
    await page.keyboard.press('ArrowDown');
    await run(page, 900);
    await page.mouse.click(pt.x, pt.y);
    await run(page, 1500);
    await expect(page.getByTestId('viewer')).toBeVisible();
    await pair(page, info, `sheet${tag}`);
  });

  test(`вещь в руках и компьютер: отсвет у края (лампа ${lamp})`, async ({ page }, info) => {
    if (lamp === 'off') await lampOff(page);
    await ringUp(page);
    await page.getByTestId('container-scene').dispatchEvent('click');
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка/, {
      timeout: 60_000,
    });
    await run(page, 1200);
    await pair(page, info, `held${tag}`);
    await page.keyboard.press('Escape');
    await run(page, 900);
    await page.getByTestId('computer-monitor').click();
    await run(page, 1200);
    await expect(page.getByTestId('computer')).toBeVisible();
    await pair(page, info, `pc${tag}`);
  });
}

/** Серия: `n` кадров через `step` мс от начала звона. */
async function series(page: Page, info: TestInfo, name: string, n: number, step: number) {
  // К началу такта: дождаться паузы, потом — первого света.
  await toBeat(page, 'dark');
  for (let k = 0; k < 100 && (await live(page)).ring === 0; k++) {
    await page.clock.runFor(25);
    await page.waitForTimeout(10);
  }
  const seen: Live[] = [];
  for (let k = 0; k < n; k++) {
    await shot(page, info, STAGE, `${name}_${String(k).padStart(2, '0')}`);
    seen.push(await live(page));
    await page.clock.runFor(step);
    await page.waitForTimeout(40);
  }
  return seen;
}

test('серия за такт: у телефона — лампа и дрожь трубки', async ({ page }, info) => {
  test.setTimeout(300_000);
  await ringUp(page);
  await page.getByTestId('desk-phone').click();
  await run(page, 1000);
  // 4,2 с — весь такт: звон 1,5 с и пауза.
  const seen = await series(page, info, 'beat_phone', 28, 150);
  // Мелкий шаг — дрожь трубки (12 раз в секунду): 14 кадров по 20 мс.
  await series(page, info, 'shake_phone', 14, 20);
  expect(seen.some((s) => s.ring === 1)).toBe(true);
  expect(seen.some((s) => s.ring === 0)).toBe(true);
});

test('серия за такт: у стола и на стене', async ({ page }, info) => {
  test.setTimeout(300_000);
  await ringUp(page);
  await series(page, info, 'beat_desk', 28, 150);
  await page.keyboard.press('ArrowUp');
  await run(page, 900);
  await series(page, info, 'beat_wall', 28, 150);
});

test.describe('«Уменьшить движение»', () => {
  test.use({ reducedMotion: 'reduce', realTimers: true });
  test('свет мигает так же, трубка не дрожит', async ({ page }, info) => {
    test.setTimeout(300_000);
    await ringUp(page);
    await page.getByTestId('desk-phone').click();
    await run(page, 300);
    const seen = await series(page, info, 'reduce_phone', 14, 150);
    expect(seen.every((s) => (s.shake ?? 0) === 0)).toBe(true);
    expect(seen.some((s) => s.ring === 1)).toBe(true);
    await page.keyboard.press('Escape');
    await page.keyboard.press('ArrowUp');
    await run(page, 300);
    await series(page, info, 'reduce_wall', 14, 300);
  });
});
