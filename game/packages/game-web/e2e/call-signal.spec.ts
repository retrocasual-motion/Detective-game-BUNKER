import type { Page } from '@playwright/test';
import { expect, test, toWall } from './fixtures.ts';

/**
 * Звонок без звука (ART-118, RG-D; CALL_SIGNAL_TASK; T-40): пока телефон на столе звенит, это видно —
 * у стола мигает лампа вызова, в остальных видах у нижнего края справа мигает красный отсвет. Сняли
 * трубку — гаснет сразу. Сроки звонка не зависят от «Уменьшить движение» (тесты идут с ним):
 * `realTimers` — без флага ускорения, время ведёт тест (часы страницы остановлены).
 */
test.use({ sealed: true, staged: true, realTimers: true });

const play = (page: Page, ms: number) =>
  page.evaluate((t) => (window as unknown as { __play: (ms: number) => void }).__play(t), ms);
interface Live {
  ring: number;
  shake?: number;
}
const live = (page: Page) =>
  page.evaluate(() => (window as unknown as { __roomLive: () => Live }).__roomLive());

/** Остановить часы страницы: дальше время идёт только шагами теста. */
async function freeze(page: Page) {
  for (let k = 1; ; k++) {
    try {
      await page.clock.pauseAt(new Date((await page.evaluate(() => Date.now())) + 40 * k));
      return;
    } catch (e) {
      if (k > 6) throw e;
    }
  }
}

/** Довести время до вспышки (лампа горит в полную силу) или до паузы (погасла). */
async function toBeat(page: Page, want: 'lit' | 'dark') {
  for (let k = 0; k < 60; k++) {
    const v = (await live(page)).ring;
    if (want === 'lit' ? v === 1 : v === 0) return;
    await page.clock.fastForward(100);
    await page.waitForTimeout(20);
  }
  throw new Error(`лампа вызова не дошла до «${want}»`);
}

/** Звонок дежурного: часы страницы уже подменены, дальше — стоят. */
async function ringUp(page: Page) {
  await page.clock.install();
  await play(page, 41 * 60_000);
  await expect(page.getByTestId('dp-lcd')).toContainText('Входящий вызов');
  await freeze(page);
}

const glow = (page: Page) => page.getByTestId('call-glow');
const opacity = (page: Page) =>
  glow(page).evaluate((el) => Number((el as HTMLElement).style.opacity));

test('звонит: у стола мигает лампа вызова; на стене и под листом — красный отсвет у края; сняли трубку — гаснет', async ({
  page,
}) => {
  await expect(page.locator('html')).toHaveAttribute('data-motion', 'reduce');
  expect((await live(page)).ring).toBe(0);
  await ringUp(page);

  // У стола: лампа вспыхивает на звон и гаснет в паузу; отсвета у края нет — видна сама лампа.
  await toBeat(page, 'lit');
  await expect(glow(page)).toHaveCount(0);
  await expect(page.getByTestId('dp-lcd')).toHaveClass(/dp-lcd-ring/);
  // «Уменьшить движение»: трубка не дрожит.
  expect((await live(page)).shake ?? 0).toBe(0);
  await toBeat(page, 'dark');
  await expect(page.getByTestId('dp-lcd')).toContainText('Входящий вызов');

  // Стена: телефона не видно — отсвет от нижнего края справа, мигает в такт.
  await toWall(page);
  await expect(glow(page)).toBeAttached();
  expect(await opacity(page)).toBe(0);
  await expect(glow(page)).toHaveAttribute('data-lit', 'false');
  await toBeat(page, 'lit');
  await expect(glow(page)).toHaveAttribute('data-lit', 'true');
  expect(await opacity(page)).toBe(1);
  // Свет, а не кнопка: мышь не ловит, лежит под кнопками интерфейса; место — в долях экрана.
  const look = await glow(page).evaluate((el) => {
    const cs = getComputedStyle(el);
    const z = (sel: string) =>
      Number(getComputedStyle(document.querySelector(sel) as Element).zIndex);
    return {
      events: cs.pointerEvents,
      image: cs.backgroundImage,
      z: Number(cs.zIndex),
      search: z('[data-testid="search-tab"]'),
      text: (el.textContent ?? '').trim(),
      kids: el.childElementCount,
    };
  });
  expect(look.events).toBe('none');
  expect(look.image).toContain('at 84% 100%');
  expect(look.z).toBeLessThan(look.search);
  // Ни слов, ни значков.
  expect(look.text).toBe('');
  expect(look.kids).toBe(0);

  // Лист: отсвет под ним (слабее), бумагу не закрывает.
  await page.getByTestId('search-tab').click();
  await page.getByTestId('search-input').fill('Ноутбук руководителя');
  await page.clock.fastForward(600);
  await page.getByTestId('search-04').locator('.search-hit').first().click();
  await page.clock.fastForward(100);
  await expect(page.getByTestId('viewer')).toBeVisible();
  await toBeat(page, 'lit');
  await expect(glow(page)).toBeAttached();
  expect(await opacity(page)).toBeCloseTo(0.83, 2);
  const under = await page.evaluate(() => {
    const z = (sel: string) =>
      Number(getComputedStyle(document.querySelector(sel) as Element).zIndex);
    return { glow: z('[data-testid="call-glow"]'), viewer: z('[data-testid="viewer"]') };
  });
  expect(under.glow).toBeLessThan(under.viewer);
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('viewer')).toHaveCount(0);

  // Вернулся к столу — отсвета нет; подошёл к телефону — тоже; лампа горит.
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
  await expect(glow(page)).toHaveCount(0);
  await page.getByTestId('desk-phone').click();
  await toBeat(page, 'lit');
  await expect(glow(page)).toHaveCount(0);
  // Снял трубку — лампа гаснет сразу, без хвоста.
  await page.getByTestId('dp-handset').click();
  await expect(page.getByTestId('dp-heard')).toContainText('Камера хранения');
  expect((await live(page)).ring).toBe(0);
  await expect(page.getByTestId('dp-lcd')).not.toHaveClass(/dp-lcd-ring/);
  await page.keyboard.press('Escape');
  await toWall(page);
  await expect(glow(page)).toHaveCount(0);
});

test('«Уменьшить движение» сроков не меняет: звонок 30 с, повтор через 30 с, короба — через 3 с после фразы', async ({
  page,
}) => {
  await expect(page.locator('html')).toHaveAttribute('data-motion', 'reduce');
  const lcd = page.getByTestId('dp-lcd');
  await ringUp(page);
  // Звенит полминуты (раньше с этой настройкой — 4 с).
  await page.clock.fastForward(27_000);
  await page.waitForTimeout(300);
  await expect(lcd).toContainText('Входящий вызов');
  await toWall(page);
  await expect(glow(page)).toBeAttached();
  await page.clock.fastForward(4_000);
  // Стих сам — отсвет гаснет вместе с ним.
  await expect(lcd).not.toContainText('Входящий вызов');
  await expect(glow(page)).toHaveCount(0);
  expect((await live(page)).ring).toBe(0);
  // Полминуты тишины (раньше — 3 с), потом звонят снова.
  await page.clock.fastForward(27_000);
  await page.waitForTimeout(1500);
  await expect(lcd).not.toContainText('Входящий вызов');
  await page.clock.fastForward(4_000);
  await expect(lcd).toContainText('Входящий вызов', { timeout: 5_000 });
  await expect(glow(page)).toBeAttached();

  // Сняли трубку и дослушали (фраза — чуть больше семи секунд, раньше — 0,3 с).
  await page.keyboard.press('ArrowDown');
  await page.getByTestId('desk-phone').click();
  await page.getByTestId('dp-handset').click();
  await expect(page.getByTestId('dp-heard')).toContainText('Камера хранения');
  await page.clock.fastForward(8_000);
  await page.keyboard.press('Escape');
  // Через две секунды после фразы короба ещё несут…
  await page.clock.fastForward(2_000);
  await toWall(page);
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
  await expect(page.getByTestId('container-seized')).toHaveCount(0);
  // …через три — вносят, пока игрок не смотрит на стол.
  await page.clock.fastForward(1_500);
  await toWall(page);
  await page.keyboard.press('ArrowDown');
  await expect(page.getByTestId('container-seized')).toBeVisible();
});
