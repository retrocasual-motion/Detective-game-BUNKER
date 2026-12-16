import type { Page, TestInfo } from '@playwright/test';
import { deskSettled, expect, STRIP, sheet, takeDevice, test, toWall } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/**
 * Этап 9 (VISUAL_RUN): блокнот — служебная книжка (`NOTEBOOK_TASK.md`). Виды для сверки с
 * образцами `design_ui/ui/notebook_final2_*`, `notebook_CT-A.png`, `notebook_size_*`: обложка,
 * страница с записью, три размера почерка, поверх листа, при погашенной лампе; серии прихода и
 * ухода по дуге AR-C2 (шаг задаёт проба — анимация стоит на паузе).
 */
const STAGE = '09';

const NOTE = [
  'позвонить ещё раз — после обеда',
  'сравнить два листа: разные даты?',
  '',
  'вопросы:',
  '— кто видел последним',
  '— откуда ключ',
  '',
  'проверить по плану второй выход',
].join('\n');

const text = (page: Page) => page.getByTestId('notebook-text');

/** Открыть блокнот; обложку (первое открытие) — пройти. */
async function openBook(page: Page, name = '') {
  await page.getByTestId('notebook-tab').click();
  const owner = page.getByTestId('notebook-owner');
  if (await owner.isVisible().catch(() => false)) {
    if (name) await owner.fill(name);
    await page.keyboard.press('Enter');
  }
  await expect(text(page)).toBeVisible();
}

/** Анимация книжки закончилась (или её нет). */
const settled = (page: Page) =>
  page.waitForFunction(() => {
    const el = document.querySelector('.notebook-book');
    return !el || el.getAnimations().every((a) => a.playState !== 'running');
  });

async function lampOff(page: Page) {
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off', { timeout: 60_000 });
  await page.waitForTimeout(800);
}

/** Серия кадров движения: анимация книжки на паузе, время ставит проба. */
async function series(page: Page, info: TestInfo, name: string, total: number, back: boolean) {
  const N = 14;
  for (let k = 0; k <= N; k++) {
    const at = back ? total * (1 - k / N) : (total * k) / N;
    await page.evaluate((t) => {
      const a = document.querySelector('.notebook-book')?.getAnimations()[0];
      if (!a) throw new Error('нет анимации книжки');
      a.pause();
      a.currentTime = t;
    }, at);
    await page.waitForTimeout(30);
    await shot(page, info, STAGE, `${name}_${String(k).padStart(2, '0')}`);
  }
}

test('обложка, страница с записью, три размера почерка', async ({ page }, info) => {
  await deskSettled(page);
  await page.getByTestId('notebook-tab').click();
  await expect(page.getByTestId('notebook-owner')).toBeVisible();
  await settled(page);
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'cover_empty');
  await page.getByTestId('notebook-owner').fill('Имя Фамилия');
  await shot(page, info, STAGE, 'cover_name');
  await page.keyboard.press('Enter');
  await expect(text(page)).toBeFocused();
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'page_empty');
  await text(page).fill(NOTE);
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'page_note_mid');
  await page.getByTestId('notebook-smaller').click();
  await page.waitForTimeout(150);
  await shot(page, info, STAGE, 'page_note_min');
  await page.getByTestId('notebook-larger').click();
  await page.getByTestId('notebook-larger').click();
  await page.waitForTimeout(150);
  await shot(page, info, STAGE, 'page_note_max');
  await page.getByTestId('notebook-smaller').click();
  // Полная страница и вторая: длинная запись переносится по словам.
  await text(page).fill(
    Array.from(
      { length: 12 },
      (_, k) => `${k + 1}. запись подлиннее, чтобы строка перенеслась по словам на следующую`,
    ).join('\n'),
  );
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'page_full_p2');
  await page.getByTestId('notebook-prev').click();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'page_full_p1');
});

test('приход и уход по дуге — серии кадров', async ({ page }, info) => {
  await deskSettled(page);
  await openBook(page);
  await text(page).fill(NOTE);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('notebook')).toHaveCount(0);
  await page.getByTestId('notebook-tab').click();
  await expect(page.getByTestId('notebook')).toBeVisible();
  await series(page, info, 'arrive', 450, false);
  await series(page, info, 'leave', 450, true);
});

test('первый приход — обложкой: серия кадров', async ({ page }, info) => {
  await deskSettled(page);
  await page.getByTestId('notebook-tab').click();
  await expect(page.getByTestId('notebook')).toBeVisible();
  await series(page, info, 'arrive_cover', 450, false);
});

test('поверх листа на стене и на доске', async ({ page }, info) => {
  await deskSettled(page);
  await openBook(page);
  await text(page).fill(NOTE);
  await page.keyboard.press('Escape');
  await toWall(page);
  await page.getByTestId('notebook-tab').click();
  await settled(page);
  await page.waitForTimeout(500);
  await shot(page, info, STAGE, 'wall_open');
  await page.keyboard.press('Escape');
  await sheet(page, '01').click(STRIP);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.getByTestId('notebook-tab').click();
  await settled(page);
  await page.waitForTimeout(600);
  await shot(page, info, STAGE, 'sheet_open');
});

test('лампа погашена; поиск рядом', async ({ page }, info) => {
  await deskSettled(page);
  await openBook(page);
  await text(page).fill(NOTE);
  await page.keyboard.press('Escape');
  await lampOff(page);
  await page.getByTestId('notebook-tab').click();
  await settled(page);
  await page.waitForTimeout(500);
  await shot(page, info, STAGE, 'lamp_off');
  await page.keyboard.press('Escape');
  await page.getByTestId('search-tab').click();
  await page.getByTestId('notebook-tab').click();
  await settled(page);
  await page.waitForTimeout(500);
  await shot(page, info, STAGE, 'with_search');
});

test('«меньше движения»: проявление без дуги', async ({ page }, info) => {
  await page.evaluate(() => {
    document.documentElement.dataset.motion = 'reduce';
  });
  await deskSettled(page);
  await openBook(page);
  await text(page).fill(NOTE);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('notebook')).toHaveCount(0);
  await page.getByTestId('notebook-tab').click();
  await expect(page.getByTestId('notebook')).toBeVisible();
  const N = 12;
  for (let k = 0; k <= N; k++) {
    await page.evaluate(
      (t) => {
        const a = document.querySelector('.notebook-book')?.getAnimations()[0];
        if (!a) throw new Error('нет анимации книжки');
        a.pause();
        a.currentTime = t;
      },
      (150 * k) / N,
    );
    await page.waitForTimeout(30);
    await shot(page, info, STAGE, `reduce_${String(k).padStart(2, '0')}`);
  }
});

// Вопрос CN этапа 8: красный отсвет звонка при открытом блокноте.
test.describe('звонок при открытом блокноте', () => {
  test.use({ sealed: true, staged: true });
  test('отсвет у нижнего края — вспышка и пауза', async ({ page }, info) => {
    await deskSettled(page);
    await openBook(page);
    await text(page).fill(NOTE);
    await settled(page);
    await page.clock.install();
    await page.evaluate(
      (t) => (window as unknown as { __play: (ms: number) => void }).__play(t),
      41 * 60_000,
    );
    await expect(page.getByTestId('call-glow')).toBeVisible();
    for (const want of ['true', 'false']) {
      for (let k = 0; k < 120; k++) {
        const lit = await page.getByTestId('call-glow').getAttribute('data-lit');
        if (lit === want) break;
        await page.clock.runFor(50);
        await page.waitForTimeout(15);
      }
      await page.clock.runFor(200);
      await page.waitForTimeout(80);
      await shot(page, info, STAGE, `call_${want === 'true' ? 'lit' : 'dark'}`);
    }
  });
});

test('поверх вещи в руках и компьютера', async ({ page }, info) => {
  await deskSettled(page);
  await openBook(page);
  await text(page).fill(NOTE);
  await page.keyboard.press('Escape');
  await takeDevice(page, '47');
  await page.getByTestId('notebook-tab').click();
  await settled(page);
  await page.waitForTimeout(900);
  await shot(page, info, STAGE, 'held_open');
});
