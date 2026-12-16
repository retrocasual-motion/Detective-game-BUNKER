import type { Page } from '@playwright/test';
import {
  deskSettled,
  expect,
  openNotebook,
  STRIP,
  savedPut,
  sheet,
  spotTag,
  test,
  toWall,
} from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/**
 * Правки автора после первого запуска (16.12; T-60, T-61): снимки для сверки глазами — бумаги и
 * раскрытые папки не лежат на стакане и шнуре телефона (в двух порядках раскрытия), под мышью у
 * вещей нет рамок и имён, блокнот у правого края (уход и листание — сериями кадров), размер
 * интерфейса у листа в руках.
 */
const STAGE = '15';

/** Раскрыть папку дела и закрыть чтение: «книга» со стопкой листов остаётся на столе. */
async function openFolder(page: Page, id: string) {
  const saved = savedPut(page);
  await spotTag(page, id).click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка/);
  await page.getByTestId('envelope-open').dispatchEvent('click');
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('viewer')).toBeHidden();
  await expect(page.getByTestId('held')).toBeHidden();
  await saved;
  await page.waitForTimeout(1500);
  await deskSettled(page);
}

// Новое дело, как у игрока: папки закрыты, лежат стопкой.
test.describe('папки дела', () => {
  test.use({ sealed: true });

  test('A: стол — папки по описи: лесенкой, мимо стакана и шнура', async ({ page }, info) => {
    await page.waitForTimeout(800);
    await shot(page, info, STAGE, 'A0_start');
    for (const [k, id] of ['bunker', 'scene', 'protocols'].entries()) {
      await openFolder(page, id);
      await page.mouse.move(5, 300);
      await shot(page, info, STAGE, `A${k + 1}_${id}`);
    }
  });

  test('B: стол — «Осмотр» и «Протоколы» раньше «Документации»', async ({ page }, info) => {
    for (const [k, id] of ['scene', 'protocols', 'bunker'].entries()) {
      await openFolder(page, id);
      await page.mouse.move(5, 300);
      await shot(page, info, STAGE, `B${k + 1}_${id}`);
    }
  });
});

test('C: под мышью — ни рамок, ни имён (вещь стола, монитор, телефон, доска)', async ({
  page,
}, info) => {
  for (const id of ['container-personal', 'computer-monitor', 'desk-phone', 'lamp-shade']) {
    await page.getByTestId(id).hover();
    await page.waitForTimeout(350);
    await shot(page, info, STAGE, `C_hover_${id}`);
  }
  // С клавиатуры — уголки и имя остаются.
  await page.keyboard.press('Tab');
  await page.getByTestId('container-personal').focus();
  await page.waitForTimeout(350);
  await shot(page, info, STAGE, 'C_keys_container-personal');
});

test('D: блокнот — у правого края; уход и листание по кадрам', async ({ page }, info) => {
  await openNotebook(page, 'Специалист');
  const words = Array.from({ length: 150 }, (_, k) => `слово${k + 1}`).join(' ');
  await page.getByTestId('notebook-text').fill(words);
  await page.keyboard.press('Control+Home');
  await page.waitForTimeout(700);
  await shot(page, info, STAGE, 'D0_notebook');
  // Листание — в замедлении ×20 (лист убирает таймер игры, на паузу его не поставить): и ход листа,
  // и срок таймера растянуты одинаково, кадры — по часам.
  const SLOW = 20;
  await page.evaluate((k) => {
    const st = window.setTimeout;
    window.setTimeout = ((fn: TimerHandler, ms?: number, ...rest: unknown[]) =>
      st(fn, ms === 320 ? ms * k : ms, ...rest)) as typeof window.setTimeout;
  }, SLOW);
  await page.addStyleTag({
    content: `.notebook-leaf { animation-duration: ${280 * SLOW}ms !important; }`,
  });
  const step = async (name: string, button: string, ms: number[]) => {
    await page.getByTestId(button).click();
    const t0 = Date.now();
    for (const t of ms) {
      await page.waitForTimeout(Math.max(0, t0 + t * SLOW - Date.now()));
      await shot(page, info, STAGE, `${name}_${String(t).padStart(3, '0')}`);
    }
    await expect(page.getByTestId('notebook-leaf')).toHaveCount(0, { timeout: 15_000 });
  };
  await step('D1_flip_next', 'notebook-next', [40, 110, 180, 250]);
  await step('D2_flip_prev', 'notebook-prev', [40, 110, 180, 250]);
  // Уход: своя анимация 420 мс.
  await page.keyboard.press('Escape');
  for (const t of [0, 100, 200, 300, 400]) {
    await page.evaluate((at) => {
      const a = document
        .querySelector('.notebook-book')
        ?.getAnimations()
        .find((x) => Number(x.effect?.getTiming().duration) === 420);
      if (!a) throw new Error('нет ухода');
      a.pause();
      a.currentTime = at;
    }, t);
    await shot(page, info, STAGE, `D3_leave_${String(t).padStart(3, '0')}`);
  }
});

test('E: лист в руках — мелкие строки кнопок, длинное название в пути переносится', async ({
  page,
}, info) => {
  await toWall(page);
  await sheet(page, '07').click(STRIP);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await page.waitForTimeout(900);
  await shot(page, info, STAGE, 'E_viewer');
  // В чтении лист стоит ниже строки пути: имя — одной строкой, на бумагу не ложится.
  const paper = await page.getByTestId('viewer-paper').boundingBox();
  if (!paper) throw new Error('нет листа');
  await page.mouse.click(paper.x + paper.width / 2, paper.y + paper.height / 2);
  await expect(page.locator('.viewer-zoom')).toHaveAttribute('data-mode', 'read');
  await page.waitForTimeout(700);
  await shot(page, info, STAGE, 'E_viewer_read');
});
