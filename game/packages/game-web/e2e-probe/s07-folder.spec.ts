import type { Page, TestInfo } from '@playwright/test';
import { expect, must, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 7 (VISUAL_RUN): папки дела — модель `design/props-web/casefolder` на столе и в руках. Виды для
 * сверки с лёгкой страницей демо: три папки на столе, каждая в руках (лицо, оборот, корешок, торцы),
 * ход обложки по кадрам, раскрытая на столе — лампа горит и погашена.
 */
const STAGE = '07';
test.use({ sealed: true });

const IDS = ['protocols', 'scene', 'bunker'] as const;

async function lampOff(page: Page) {
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off', { timeout: 60_000 });
  await page.waitForTimeout(800);
}

async function turn(page: Page, dx: number, dy = 0) {
  const v = must(page.viewportSize());
  const x0 = v.width * 0.5 - 420;
  const y0 = v.height * 0.5 + 250;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  await page.mouse.move(x0 + dx, y0 + dy, { steps: 8 });
  await page.mouse.up();
  await page.waitForTimeout(900);
}

async function reset(page: Page) {
  const v = must(page.viewportSize());
  await page.mouse.click(v.width * 0.5 - 420, v.height * 0.5 + 250, { button: 'right' });
  await page.waitForTimeout(1200);
}

async function folderUp(page: Page, id: string) {
  await page.getByTestId(`container-${id}`).dispatchEvent('click');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка/);
  await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', 'casefolder:full', {
    timeout: 60_000,
  });
  await page.waitForTimeout(1200);
}

async function views(page: Page, info: TestInfo, id: string, tag: string) {
  const v = must(page.viewportSize());
  await shot(page, info, STAGE, `hands_${id}_front${tag}`);
  await turn(page, 120, 50);
  await shot(page, info, STAGE, `hands_${id}_turned${tag}`);
  await reset(page);
  await turn(page, 349);
  await shot(page, info, STAGE, `hands_${id}_back${tag}`);
  await reset(page);
  // Корешок: папка ребром, лентой к игроку.
  await turn(page, 150);
  await shot(page, info, STAGE, `hands_${id}_spine${tag}`);
  await reset(page);
  // Торцы: верхний и нижний.
  await turn(page, 0, 160);
  await shot(page, info, STAGE, `hands_${id}_edge_top${tag}`);
  await reset(page);
  await turn(page, 0, -160);
  await shot(page, info, STAGE, `hands_${id}_edge_bottom${tag}`);
  await reset(page);
  await page.mouse.move(v.width / 2, v.height * 0.36);
  for (let k = 0; k < 20; k++) await page.mouse.wheel(0, -120);
  await page.waitForTimeout(1000);
  await shot(page, info, STAGE, `hands_${id}_zoom${tag}`);
  for (let k = 0; k < 20; k++) await page.mouse.wheel(0, 120);
  await page.waitForTimeout(800);
}

test('три папки на столе; каждая в руках со всех сторон: лампа горит', async ({ page }, info) => {
  test.setTimeout(420_000);
  const out: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning' || m.type() === 'error') out.push(`${m.type()}: ${m.text()}`);
  });
  await expect(page.locator('.desk3d canvas')).toHaveAttribute('data-folders', /model|code/, {
    timeout: 60_000,
  });
  console.log('папки на столе:', await page.locator('.desk3d canvas').getAttribute('data-folders'));
  await page.waitForTimeout(1500);
  await shot(page, info, STAGE, 'desk_closed');
  for (const id of IDS) {
    await folderUp(page, id);
    await views(page, info, id, '');
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toBeHidden();
  }
  console.log([...new Set(out)].join('\n') || 'консоль чистая');
});

test('три папки на столе и папка в руках: лампа погашена', async ({ page }, info) => {
  test.setTimeout(300_000);
  await expect(page.locator('.desk3d canvas')).toHaveAttribute('data-folders', /model|code/, {
    timeout: 60_000,
  });
  await lampOff(page);
  await shot(page, info, STAGE, 'desk_closed_off');
  await folderUp(page, 'scene');
  await views(page, info, 'scene', '_off');
});

for (const lamp of ['on', 'off'] as const)
  test(`ход обложки по кадрам, первый лист, раскрытая папка на столе: лампа ${lamp}`, async ({
    page,
  }, info) => {
    test.setTimeout(300_000);
    const tag = lamp === 'off' ? '_off' : '';
    if (lamp === 'off') await lampOff(page);
    await folderUp(page, 'bunker');
    const spot = must(await page.getByTestId('envelope-open').boundingBox());
    // Навели на край обложки — она приподнялась.
    await page.mouse.move(spot.x + spot.width / 2, spot.y + spot.height / 2);
    await page.waitForTimeout(700);
    await shot(page, info, STAGE, `open_hover${tag}`);
    await page.mouse.down();
    await page.mouse.up();
    // Ход обложки: 1,3 с — 18 кадров.
    await burst(page, info, STAGE, `open_run${tag}`, 18, 40);
    await expect(page.getByTestId('viewer')).toBeVisible({ timeout: 15_000 });
    await page.waitForTimeout(800);
    await shot(page, info, STAGE, `open_first_sheet${tag}`);
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('viewer')).toBeHidden();
    await expect(page.getByTestId('held')).toBeHidden();
    await page.waitForTimeout(1500);
    await shot(page, info, STAGE, `desk_open${tag}`);
  });

// Ход обложки — 1,3 с: снимок на видеокарте идёт 0,15–0,2 с, в ход попадает шесть-семь кадров. Время
// страницы ведём сами, шагами по 60 мс, — 24 кадра на ход.
for (const lamp of ['on', 'off'] as const)
  test(`ход обложки — серия с управляемым временем: лампа ${lamp}`, async ({ page }, info) => {
    test.setTimeout(300_000);
    const tag = lamp === 'off' ? '_off' : '';
    if (lamp === 'off') await lampOff(page);
    await page.clock.install();
    await folderUp(page, 'scene');
    const spot = must(await page.getByTestId('envelope-open').boundingBox());
    await page.mouse.move(spot.x + spot.width / 2, spot.y + spot.height / 2);
    await page.waitForTimeout(700);
    for (let k = 1; ; k++) {
      try {
        await page.clock.pauseAt(new Date((await page.evaluate(() => Date.now())) + 40 * k));
        break;
      } catch (e) {
        if (k > 6) throw e;
      }
    }
    await page.mouse.down();
    await page.mouse.up();
    const canvas = page.locator('.held canvas');
    for (let k = 0; k < 24; k++) {
      await shot(page, info, STAGE, `open_steps${tag}_${String(k).padStart(2, '0')}`);
      await page.clock.runFor(60);
    }
    await expect(canvas).toHaveAttribute('data-folder', 'open');
    await page.clock.resume();
    await expect(page.getByTestId('viewer')).toBeVisible({ timeout: 15_000 });
  });

test.describe('«Уменьшить движение»', () => {
  test.use({ reducedMotion: 'reduce' });
  test('обложка открывается сразу, без хода', async ({ page }, info) => {
    await folderUp(page, 'scene');
    await shot(page, info, STAGE, 'still_closed');
    await page.getByTestId('envelope-open').dispatchEvent('click');
    await expect(page.getByTestId('viewer')).toBeVisible({ timeout: 15_000 });
    await shot(page, info, STAGE, 'still_first_sheet');
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('viewer')).toBeHidden();
    await page.waitForTimeout(1200);
    await shot(page, info, STAGE, 'still_desk_open');
  });
});

// Все три папки раскрыты: «книги» лежат одна на другой со сдвигом к игроку (вопрос автору FO).
test('раскрыты все три папки', async ({ page }, info) => {
  test.setTimeout(300_000);
  for (const id of ['bunker', 'scene', 'protocols']) {
    await folderUp(page, id);
    await page.getByTestId('envelope-open').dispatchEvent('click');
    await expect(page.getByTestId('viewer')).toBeVisible({ timeout: 15_000 });
    await page.waitForTimeout(400);
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('viewer')).toBeHidden();
    await expect(page.getByTestId('held')).toBeHidden();
    await page.waitForTimeout(1500);
    await shot(page, info, STAGE, `desk_open_after_${id}`);
  }
});
