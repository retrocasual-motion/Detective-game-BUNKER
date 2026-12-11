import type { Page } from '@playwright/test';
import { expect, must, test } from './fixtures.ts';

/**
 * Комната готовыми кадрами (T-34, T-35; прогон «вид игры», этап 3). На компьютере автора кадры есть
 * (`bunker-media`), в CI их нет — комната рисуется серой заглушкой. Проверки верны в обоих случаях:
 * то, что относится только к кадрам, проверяется, когда они загрузились.
 */
const scene = (page: Page) => page.getByTestId('scene');

/** Кадры загрузились ('on') или их нет ('off'). */
async function frames(page: Page): Promise<'on' | 'off'> {
  await expect(scene(page)).not.toHaveAttribute('data-frames', 'wait', { timeout: 20_000 });
  const mode = await scene(page).getAttribute('data-frames');
  expect(['on', 'off']).toContain(mode);
  return mode as 'on' | 'off';
}

async function at(page: Page, spot: 'desk' | 'wall' | 'phone') {
  await expect(scene(page)).toHaveAttribute('data-spot', spot, { timeout: 15_000 });
  await expect(scene(page)).toHaveAttribute('data-moving', 'false');
}

/** Яркость участка заднего холста (доли ширины и высоты окна): 0 — чёрный. */
const backAt = (page: Page, fx: number, fy: number) =>
  page.evaluate(
    ([x, y]) => {
      const c = document.querySelector<HTMLCanvasElement>('canvas.scene-decor');
      const g = c?.getContext('2d');
      if (!c || !g) return -1;
      const d = g.getImageData(Math.round(c.width * x), Math.round(c.height * y), 6, 6).data;
      let sum = 0;
      for (let i = 0; i < d.length; i += 4) sum += (d[i] ?? 0) + (d[i + 1] ?? 0) + (d[i + 2] ?? 0);
      return sum / (d.length / 4) / 3;
    },
    [fx, fy] as const,
  );

test('стол, доска, телефон: камера доходит и встаёт; комната нарисована', async ({ page }) => {
  const mode = await frames(page);
  // Стол: низ кадра — столешница, не чёрное поле.
  expect(await backAt(page, 0.5, 0.85)).toBeGreaterThan(4);
  // Вещи следователя щёлкаются там, где стоят: монитор — в правой половине окна, выше стола.
  const vp = must(page.viewportSize(), 'окно');
  const monitor = must(await page.getByTestId('computer-monitor').boundingBox(), 'монитор');
  expect(monitor.x).toBeGreaterThan(vp.width * 0.5);
  expect(monitor.y + monitor.height).toBeLessThan(vp.height * 0.75);

  await page.getByTestId('nav-up').click();
  await at(page, 'wall');
  // Лист висит на пробке: он внутри окна, а пробка под ним — кадр (или пробка заглушки).
  const card = must(await page.getByTestId('wall-01').boundingBox(), 'лист 01');
  expect(card.x).toBeGreaterThan(0);
  expect(card.x + card.width).toBeLessThan(vp.width);
  if (mode === 'on') {
    expect(await backAt(page, 0.5, 0.5)).toBeGreaterThan(20);
    // Своего фона у доски нет: пробку даёт кадр.
    expect(
      await page.locator('.canvas-surface').evaluate((e) => getComputedStyle(e).backgroundColor),
    ).toBe('rgba(0, 0, 0, 0)');
  }

  await page.getByTestId('nav-down').click();
  await at(page, 'desk');
  await page.getByTestId('desk-phone').click();
  await at(page, 'phone');
  // Кнопки телефона — на своих местах в кадре: нажимаются, номер набирается.
  await page.getByTestId('dp-key-5').click();
  await expect(page.getByTestId('dp-number')).toContainText('5');
  await page.getByTestId('nav-phone-back').click();
  await at(page, 'desk');
});

test('у доски пробка идёт за листами: сдвиг и приближение не оставляют чёрного поля', async ({
  page,
}) => {
  const mode = await frames(page);
  await page.getByTestId('nav-up').click();
  await at(page, 'wall');
  const vp = must(page.viewportSize(), 'окно');
  const before = must(await page.getByTestId('wall-01').boundingBox(), 'лист 01');
  // Приблизить у правого нижнего угла и утащить доску до упора влево-вверх.
  await page.mouse.move(vp.width * 0.8, vp.height * 0.7);
  for (let i = 0; i < 6; i++) await page.mouse.wheel(0, -300);
  for (let i = 0; i < 4; i++) {
    await page.mouse.move(vp.width * 0.85, vp.height * 0.8);
    await page.mouse.down();
    await page.mouse.move(vp.width * 0.1, vp.height * 0.15, { steps: 4 });
    await page.mouse.up();
  }
  const after = await page.getByTestId('wall-01').boundingBox();
  expect(after?.width ?? 0, 'доска приближена').toBeGreaterThan(before.width * 1.5);
  if (mode === 'on') {
    // Четыре угла и середина окна — стена или пробка кадра, не пустота за его краем.
    for (const [x, y] of [
      [0.03, 0.05],
      [0.97, 0.05],
      [0.03, 0.95],
      [0.97, 0.95],
      [0.5, 0.5],
    ] as const)
      expect(await backAt(page, x, y), `точка ${x}, ${y}`).toBeGreaterThan(0.5);
  }
});

test('лампа: цепочка гасит и зажигает; листы доски берут свет доски', async ({ page }) => {
  const mode = await frames(page);
  await expect(scene(page)).toHaveAttribute('data-lamp', 'on');
  const desk = await backAt(page, 0.35, 0.8);
  await page.getByTestId('lamp-chain').click();
  await expect(scene(page)).toHaveAttribute('data-lamp', 'off');
  if (mode === 'on') {
    // Стол у лампы темнеет.
    await expect.poll(() => backAt(page, 0.35, 0.8)).toBeLessThan(desk * 0.8);
    // Свет доски на листе: слой умножения включён и лежит на бумаге.
    await expect(scene(page)).toHaveAttribute('data-card-light', 'on', { timeout: 15_000 });
    const light = page.getByTestId('wall-01').locator('.card-light');
    expect(await light.evaluate((e) => getComputedStyle(e).mixBlendMode)).toBe('multiply');
    expect(await light.evaluate((e) => getComputedStyle(e).display)).toBe('block');
  } else {
    // Без кадров слоя света нет — листы как в разметке.
    const light = page.getByTestId('wall-01').locator('.card-light');
    expect(await light.evaluate((e) => getComputedStyle(e).display)).toBe('none');
  }
  await page.getByTestId('lamp-chain').click();
  await expect(scene(page)).toHaveAttribute('data-lamp', 'on');
});

test.describe('с движением', () => {
  test.use({ reducedMotion: 'no-preference' });

  test('переходы камеры идут путём: к доске 0,6 с, к телефону 0,8 с; от телефона к доске — через стол', async ({
    page,
  }) => {
    await frames(page);
    const timed = async (go: () => Promise<void>, spot: 'desk' | 'wall' | 'phone') => {
      const t0 = Date.now();
      await go();
      await at(page, spot);
      return Date.now() - t0;
    };
    // Первый переход может подождать догрузки опорных кадров — меряем второй.
    await timed(() => page.getByTestId('nav-up').click(), 'wall');
    await timed(() => page.getByTestId('nav-down').click(), 'desk');
    const wall = await timed(() => page.getByTestId('nav-up').click(), 'wall');
    expect(wall).toBeGreaterThan(450);
    expect(wall).toBeLessThan(4000);
    await timed(() => page.getByTestId('nav-down').click(), 'desk');
    await timed(() => page.getByTestId('desk-phone').click(), 'phone');
    await timed(() => page.getByTestId('nav-phone-back').click(), 'desk');
    const phone = await timed(() => page.getByTestId('desk-phone').click(), 'phone');
    expect(phone).toBeGreaterThan(650);
    expect(phone).toBeLessThan(4000);
    // От телефона к доске (стрелку нажали, пока камера ещё отходит от телефона): сначала к столу
    // (0,8 с), потом к доске (0,6 с) — два хода подряд, а не прямой путь без опорных кадров.
    const both = await timed(async () => {
      await page.getByTestId('nav-phone-back').click();
      await page.keyboard.press('ArrowUp');
    }, 'wall');
    expect(both).toBeGreaterThan(1200);
  });

  test('кадры пути не отдались — камера всё равно доходит до доски и до телефона (T-34l)', async ({
    page,
  }) => {
    // Опорные кадры пути и подлёта сервер не отдаёт; кадр стола и плита доски — есть.
    await page.route(/\/api\/room\/(path|fly)_(on|off)_\d+\.webp/, (r) => r.abort());
    await page.reload();
    await frames(page);
    await page.getByTestId('nav-up').click();
    await at(page, 'wall');
    await expect(page.getByTestId('wall-01')).toBeVisible();
    await page.getByTestId('nav-down').click();
    await at(page, 'desk');
    await page.getByTestId('desk-phone').click();
    await at(page, 'phone');
    await page.getByTestId('dp-key-5').click();
    await expect(page.getByTestId('dp-number')).toContainText('5');
  });
});
