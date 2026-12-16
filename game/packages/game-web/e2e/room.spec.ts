import { at, expect, expectErrors, must, test, toWall } from './fixtures.ts';

const scene = (page: import('@playwright/test').Page) => page.getByTestId('scene');

test('старт — вид «Стол»: стол от первого лица, доска на стене за ним', async ({ page }) => {
  await expect(scene(page)).toHaveAttribute('data-view', 'desk');
  // Доска видна сверху экрана, но в 3D (меньше экрана) и не принимает щелчков.
  const board = await page.getByTestId('view-wall').boundingBox();
  const v = must(page.viewportSize(), 'окно');
  expect(board?.width ?? 9999).toBeLessThan(v.width * 0.8);
  expect(board?.y ?? 9999).toBeLessThan(v.height * 0.15);
});

test('стрелка вверху — стена, внизу — обратно стол; клавиши ↑ и ↓ дублируют', async ({ page }) => {
  await page.getByTestId('nav-up').click();
  await expect(scene(page)).toHaveAttribute('data-view', 'wall');
  await page.getByTestId('nav-down').click();
  await expect(scene(page)).toHaveAttribute('data-view', 'desk');
  await toWall(page);
  await page.keyboard.press('ArrowDown');
  await expect(scene(page)).toHaveAttribute('data-view', 'desk');
});

test('щелчок по доске со стола ведёт к стене', async ({ page }) => {
  await page.getByTestId('zone-wall').click();
  await expect(scene(page)).toHaveAttribute('data-view', 'wall');
});

test('вид сохраняется после перезагрузки', async ({ page }) => {
  const saved = page.waitForResponse(
    (r) => r.url().endsWith('/api/state') && r.request().method() === 'PUT',
  );
  await toWall(page);
  await saved;
  await page.reload();
  await expect(scene(page)).toHaveAttribute('data-view', 'wall');
});

test('в покое стена лежит ровно на экране (без 3D)', async ({ page }) => {
  await toWall(page);
  expect(await page.getByTestId('view-wall').boundingBox()).toEqual({
    x: 0,
    y: 0,
    ...must(page.viewportSize(), 'окно'),
  });
});

test('при 1366×768 нет горизонтальной прокрутки, стрелки и уголок папки на экране', async ({
  page,
}) => {
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  expect(overflow).toBe(false);
  for (const id of ['nav-up', 'solve-case']) {
    await expect(page.getByTestId(id)).toBeInViewport();
  }
  await toWall(page);
  await expect(page.getByTestId('nav-down')).toBeInViewport();
});

test('стрелки вплотную к краю, подписи видны всегда (UX-F1, F2)', async ({ page }) => {
  const up = await page.getByTestId('nav-up').boundingBox();
  expect(up?.y).toBe(0);
  await expect(page.getByTestId('nav-up')).toContainText('Стена');
  await toWall(page);
  const down = must(await page.getByTestId('nav-down').boundingBox(), 'down');
  expect(down.y + down.height).toBe(must(page.viewportSize(), 'окно').height);
  await expect(page.getByTestId('nav-down')).toContainText('Стол');
});

test('сервер ответил 503 при загрузке — игра повторяет запрос и открывается', async ({ page }) => {
  expectErrors();
  let failures = 2;
  await page.route('**/api/state', (route) => {
    if (route.request().method() === 'GET' && failures > 0) {
      failures--;
      return route.fulfill({ status: 503, body: '{"error":"база не готова"}' });
    }
    return route.continue();
  });
  await page.reload();
  await expect(scene(page)).toHaveAttribute('data-view', 'desk', { timeout: 15_000 });
});

test.describe('с анимацией', () => {
  test.use({ reducedMotion: 'no-preference' });

  test('щелчок во время перехода сразу ведёт к новой цели (MOVE-A)', async ({ page }) => {
    await page.getByTestId('nav-up').click();
    await expect(scene(page)).toHaveAttribute('data-moving', 'true');
    await page.getByTestId('nav-down').click();
    await expect(scene(page)).toHaveAttribute('data-view', 'desk');
    await expect(scene(page)).toHaveAttribute('data-moving', 'false');
  });

  test('переход идёт движением камеры и заканчивается ровной стеной', async ({ page }) => {
    await page.getByTestId('nav-up').click();
    await expect(scene(page)).toHaveAttribute('data-moving', 'true');
    await expect(scene(page)).toHaveAttribute('data-moving', 'false');
    expect(await page.getByTestId('view-wall').boundingBox()).toEqual({
      x: 0,
      y: 0,
      ...must(page.viewportSize(), 'окно'),
    });
  });

  test('к стене — в тот же вид, что со стола (ZM-B): доска внутри не двигается; от стены к столу — одно плавное движение без скачка', async ({
    page,
  }) => {
    const world = page.locator('.wall .canvas-world');
    const zoomOf = (style: string | null) => Number(/scale\(([\d.]+)\)/.exec(style ?? '')?.[1]);
    const fit = zoomOf(await world.getAttribute('style'));
    // Туда и обратно — по кадрам: масштаб в коде и то, что на экране (ширина карточки).
    const run = (key: string) =>
      page.evaluate(async (k) => {
        const el = document.querySelector<HTMLElement>('.wall .canvas-world');
        const card = document.querySelector('[data-testid="wall-01"]');
        const sc = document.querySelector('[data-testid="scene"]');
        const out: { z: number; w: number; moving: boolean }[] = [];
        window.dispatchEvent(new KeyboardEvent('keydown', { key: k }));
        // Не меньше секунды и пока после хода не набралось пять кадров покоя (но не дольше 4 с):
        // с живыми частями кадр перехода в автотестах (программная отрисовка) идёт дольше 100 мс,
        // и за ровно одну секунду кадров покоя могло не хватить — счёт мерил бы скорость машины.
        const from = performance.now();
        let rest = 0;
        while (performance.now() < from + 1000 || (rest < 5 && performance.now() < from + 4000)) {
          await new Promise(requestAnimationFrame);
          const moving = sc?.getAttribute('data-moving') === 'true';
          rest = moving ? 0 : rest + 1;
          out.push({
            z: Number(/scale\(([\d.]+)\)/.exec(el?.style.transform ?? '')?.[1]),
            w: card?.getBoundingClientRect().width ?? 0,
            moving,
          });
        }
        return out;
      }, key);
    // Стол → стена: масштаб доски — всё время тот, что со стола (летит только камера).
    const up = await run('ArrowUp');
    for (const f of up) expect(f.z).toBeCloseTo(fit, 3);
    // Кадры пути могли ещё грузиться (переход ждёт их, T-34l) — дождаться стены.
    await expect(scene(page)).toHaveAttribute('data-view', 'wall');
    await expect(scene(page)).toHaveAttribute('data-moving', 'false');
    // У стены приблизились…
    await page.mouse.move(...at(page, 683, 400));
    await page.mouse.wheel(0, -1200);
    await expect
      .poll(async () => zoomOf(await world.getAttribute('style')))
      .toBeGreaterThan(fit * 1.5);
    const mine = zoomOf(await world.getAttribute('style'));
    // …стена → стол: масштаб перетекает (есть промежуточные значения), а не скачет: по кадрам он
    // только убывает, и между «своим» и общим видом есть хотя бы два разных промежуточных значения.
    // Раньше ждали «больше трёх» промежуточных кадров: с кадрами комнаты в автотестах (программная
    // отрисовка) кадр перехода идёт ~100 мс — за 0,6 с их шесть-семь, и счёт мерил бы скорость
    // машины; взамен добавлена проверка «только убывает» (скачок назад её не проходит).
    const seen = await run('ArrowDown');
    const mid = new Set(seen.filter((f) => f.z > fit * 1.05 && f.z < mine * 0.95).map((f) => f.z));
    expect(mid.size).toBeGreaterThanOrEqual(2);
    for (let i = 1; i < seen.length; i++)
      expect(seen[i]?.z ?? 0).toBeLessThanOrEqual((seen[i - 1]?.z ?? 0) + 1e-6);
    expect(seen.at(-1)?.z).toBeCloseTo(fit, 3);
    // Одно движение: полёт кончился — доска на экране уже стоит (без второго движения
    // вдогонку и без скачка в конце: CSS-переход на камере доски накладывался на кадры).
    const rest = seen.filter((f) => !f.moving);
    expect(rest.length).toBeGreaterThan(3);
    const last = seen.at(-1)?.w ?? 0;
    for (const f of rest) expect(Math.abs(f.w - last)).toBeLessThan(1);
    const lastMoving = seen.filter((f) => f.moving).at(-1)?.w ?? 0;
    expect(Math.abs(lastMoving - last) / last).toBeLessThan(0.05);
    // Снова к стене — место не запомнено: тот же вид, что со стола.
    const again = await run('ArrowUp');
    expect(again.at(-1)?.z).toBeCloseTo(fit, 3);
  });
});

test('двойной щелчок по стрелке не возвращает обратно (UN-2)', async ({ page }) => {
  await page.getByTestId('nav-up').dblclick();
  await expect(scene(page)).toHaveAttribute('data-view', 'wall');
});

test('со стола доска видна целиком: приближение у стены на неё не влияет', async ({ page }) => {
  const world = page.locator('.wall .canvas-world');
  const desk = await world.getAttribute('style');
  await toWall(page);
  await page.mouse.move(...at(page, 683, 400));
  await page.mouse.wheel(0, -1200);
  await expect.poll(() => world.getAttribute('style')).not.toBe(desk);
  await page.keyboard.press('ArrowDown');
  await expect(scene(page)).toHaveAttribute('data-view', 'desk');
  await expect.poll(() => world.getAttribute('style')).toBe(desk);
});

test('у стены и со стола — одна доска (WB-C): вся доска на пробке кадра, по центру; дальше не отдалить', async ({
  page,
}) => {
  const world = page.locator('.wall .canvas-world');
  const desk = await world.getAttribute('style');
  await toWall(page);
  // Подошли — тот же кадр, что со стола (ZM-B).
  expect(await world.getAttribute('style')).toBe(desk);
  const cork = await page.locator('.wall .canvas-surface').boundingBox();
  if (!cork) throw new Error('нет пробки');
  // Мир доски лежит на пробке кадра комнаты (T-34c): по высоте — доля пробки в кадре (0,737 высоты
  // окна 16 : 9), по центру по обеим осям; вокруг — рама и стена кадра, а не поле в 24 px, как было
  // с доской во весь экран.
  const v = must(page.viewportSize(), 'окно');
  expect(cork.height / v.height).toBeCloseTo(0.737, 2);
  expect(cork.y).toBeGreaterThan(24);
  expect(v.width - (cork.x + cork.width)).toBeCloseTo(cork.x, 0);
  expect(v.height - (cork.y + cork.height)).toBeCloseTo(cork.y, 0);
  // Колесо «от себя» — доска не мельчает: это и есть самый общий вид.
  await page.mouse.move(...at(page, 683, 400));
  await page.mouse.wheel(0, 2000);
  await page.waitForTimeout(100);
  expect(await world.getAttribute('style')).toBe(desk);
});
