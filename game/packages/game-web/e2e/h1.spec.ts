import type { Page } from '@playwright/test';
import {
  expect,
  expectErrors,
  leavePc,
  must,
  STRIP,
  sheet,
  takeDevice,
  test,
  toWall,
  units,
} from './fixtures.ts';

/**
 * Основа интерфейса H1 (ART-79…ART-81; vscode-tasks/UI_S11_TASK.md, блоки A–C): кнопки по углам и
 * скобки, наведение на вещь, строка сохранения, путь «ESC Стол / вещь» и подсказки мыши.
 */

/**
 * Единица интерфейса (theme/h1.css, --u): 0,7 единицы кадра 1280×720, не меньше 0,8 px. Тесты
 * размеров переписаны под неё (T-60, правка автора 16.12: интерфейс мельче на треть) — прежде
 * мерили единицей кадра.
 */
const unit = (page: Page) => units(page);

/** Цвет скобок кнопки (слой ::after) или null, если скобок нет. */
const bracket = (page: Page, id: string) =>
  page.getByTestId(id).evaluate((el) => {
    const after = getComputedStyle(el, '::after');
    if (after.content === 'none' || !after.backgroundImage.includes('gradient')) return null;
    return /rgb\([^)]+\)/.exec(after.backgroundImage)?.[0] ?? null;
  });

test('H1: кнопки — на строках сверху и снизу; скобки только у «Решить дело» (красные), «Поиск» и «Блокнот» (белые)', async ({
  page,
}) => {
  const { vp, u } = unit(page);
  const box = async (id: string) => must(await page.getByTestId(id).boundingBox(), id);

  // Верхняя строка (60 при 720): «Меню» слева, «Решить дело» за ним, «▲ Стена» по центру, «Поиск» справа.
  const menu = await box('menu-tab');
  const solve = await box('solve-case');
  const up = await box('nav-up');
  const search = await box('search-tab');
  for (const [name, b] of Object.entries({ menu, solve, up, search })) {
    expect(b.y, `${name}: в верхней строке`).toBeGreaterThanOrEqual(0);
    expect(b.y + b.height, `${name}: в верхней строке`).toBeLessThanOrEqual(60 * u + 1);
  }
  expect(menu.x).toBeLessThan(30 * u);
  expect(solve.x).toBeGreaterThan(menu.x + menu.width - 1);
  expect(Math.abs(up.x + up.width / 2 - vp.width / 2), '«Стена» по центру').toBeLessThan(3);
  expect(vp.width - (search.x + search.width)).toBeLessThan(30 * u);
  // Нижняя строка: «Блокнот» справа.
  const note = await box('notebook-tab');
  expect(note.y).toBeGreaterThanOrEqual(vp.height - 60 * u - 1);
  expect(vp.width - (note.x + note.width)).toBeLessThan(30 * u);

  // Надписи: Roboto Condensed 300, прописными, 20 при 720, разрядка 3.
  for (const id of ['menu-tab', 'solve-case', 'nav-up', 'search-tab', 'notebook-tab']) {
    const f = await page.getByTestId(id).evaluate((el) => {
      const cs = getComputedStyle(el);
      return {
        family: cs.fontFamily,
        weight: cs.fontWeight,
        size: Number.parseFloat(cs.fontSize),
        upper: cs.textTransform,
        spacing: Number.parseFloat(cs.letterSpacing),
      };
    });
    expect(f.family, id).toContain('Roboto Condensed');
    expect(f.weight, id).toBe('300');
    expect(f.upper, id).toBe('uppercase');
    expect(Math.abs(f.size - 20 * u), id).toBeLessThan(0.6);
    expect(Math.abs(f.spacing - 3 * u), id).toBeLessThan(0.3);
  }

  // Скобки: красные — только «Решить дело»; белые — «Поиск» и «Блокнот»; у «Меню» и «Стены» их нет.
  expect(await bracket(page, 'solve-case')).toBe('rgb(196, 34, 34)');
  expect(await bracket(page, 'search-tab')).toBe('rgb(210, 210, 206)');
  expect(await bracket(page, 'notebook-tab')).toBe('rgb(210, 210, 206)');
  expect(await bracket(page, 'menu-tab')).toBeNull();
  expect(await bracket(page, 'nav-up')).toBeNull();

  // У стены — «▼ Стол» по центру нижней строки, «Блокнот» на месте.
  await toWall(page);
  const down = await box('nav-down');
  expect(down.y).toBeGreaterThanOrEqual(vp.height - 60 * u - 1);
  expect(Math.abs(down.x + down.width / 2 - vp.width / 2)).toBeLessThan(3);
  await expect(page.getByTestId('nav-down')).toHaveText(/▼\s*Стол/);
  await expect(page.getByTestId('notebook-tab')).toBeVisible();
});

// Переписан (T-60, правка автора 16.12: «рамки, подписи, стрелочки — всё убрать»): прежде уголки и
// выноска имени показывались под мышью. Теперь под мышью вещь ничем не помечена, а игроку с
// клавиатуры (Tab) уголки и имя остаются.
test('H1: под мышью вещь стола ничем не помечена; с клавиатуры (Tab) — белые уголки и выноска с именем; подсказки браузера нет; у лампы выноски нет', async ({
  page,
}) => {
  const spot = page.getByTestId('container-personal');
  await expect(spot).toBeVisible();
  // Имя — в выноске, а не текстом кнопки и не в title.
  await expect(spot).not.toHaveAttribute('title');
  const corners = spot.locator('.h1-corners');
  const lead = spot.locator('.h1-lead');
  await expect(corners).toHaveCSS('opacity', '0');
  await expect(lead).toHaveCSS('opacity', '0');
  // Мышь: ни уголков, ни имени, ни контура.
  await spot.hover();
  await page.waitForTimeout(300);
  await expect(corners).toHaveCSS('opacity', '0');
  await expect(lead).toHaveCSS('opacity', '0');
  await expect(spot).toHaveCSS('outline-style', 'none');
  // Щёлкнули вещь мышью и вернулись клавишей Esc — уголки у неё не всплывают (фокус остался на
  // вещи, и браузер считает его «клавиатурным»: так они всплывали у последней нажатой вещи).
  const monitor = page.getByTestId('computer-monitor');
  await monitor.click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await leavePc(page);
  await page.waitForTimeout(300);
  await expect(monitor.locator('.h1-corners')).toHaveCSS('opacity', '0');
  await expect(monitor.locator('.h1-lead')).toHaveCSS('opacity', '0');
  // Клавиатура: Tab — и у выбранной вещи уголки и имя.
  await page.keyboard.press('Tab');
  await spot.focus();
  await expect(corners).toHaveCSS('opacity', '1');
  await expect(lead).toHaveCSS('opacity', '1');
  const name = lead.locator('.h1-lead-name');
  await expect(name).toHaveAttribute('data-name', /Личные вещи/);
  expect(await name.evaluate((el) => getComputedStyle(el, '::after').content)).toContain(
    'Личные вещи',
  );
  // Красная точка выноски.
  await expect(lead.locator('.h1-lead-dot')).toHaveCSS('background-color', 'rgb(196, 34, 34)');
  // Взялись за мышь — погасло.
  await page.mouse.move(5, 300);
  await page.mouse.move(8, 304);
  await expect(corners).toHaveCSS('opacity', '0');
  await expect(lead).toHaveCSS('opacity', '0');
  // Лампа (цепочка, плафон, ножка): уголки есть, выноски с именем нет.
  const lamp = page.locator('.desk-spot', { has: page.locator('.h1-corners') }).filter({
    hasNot: page.locator('.h1-lead'),
  });
  await expect(lamp).toHaveCount(3);
  for (const k of [0, 1, 2]) await expect(lamp.nth(k)).toHaveAttribute('data-testid', /^lamp-/);
});

test('T-60: лампа гаснет и зажигается щелчком по самой лампе — по плафону и по ножке', async ({
  page,
}) => {
  const scene = page.getByTestId('scene');
  await expect(scene).toHaveAttribute('data-lamp', 'on');
  await page.getByTestId('lamp-shade').click();
  await expect(scene).toHaveAttribute('data-lamp', 'off', { timeout: 60_000 });
  await page.getByTestId('lamp-foot').click();
  await expect(scene).toHaveAttribute('data-lamp', 'on', { timeout: 60_000 });
});

test('ST-3: изменение сохранилось — «Сохранено» внизу слева гаснет само; сбой — «Не сохранено — нет связи [Повторить]», «Повторить» сохраняет', async ({
  page,
}) => {
  expectErrors();
  const { vp, u } = unit(page);
  await toWall(page);
  const drag = async (id: string, to: { x: number; y: number }) => {
    const b = must(await sheet(page, id).boundingBox(), id);
    await page.mouse.move(b.x + STRIP.position.x, b.y + STRIP.position.y);
    await page.mouse.down();
    await page.mouse.move(to.x, to.y, { steps: 8 });
    await page.mouse.up();
  };
  // Обычное сохранение: строка на линии «Блокнота», слева; показалась и ушла.
  await drag('02', { x: 320, y: 600 });
  const ok = page.getByTestId('save-ok');
  await expect(ok).toBeVisible();
  await expect(ok).toHaveText('Сохранено');
  const okBox = must(await ok.boundingBox(), 'строка');
  expect(okBox.x).toBeLessThan(40 * u);
  expect(okBox.y).toBeGreaterThanOrEqual(vp.height - 60 * u - 1);
  await expect(ok).toHaveCount(0, { timeout: 5000 });

  // Сбой: строка держится, пока не сохранится.
  await page.route('**/api/state', (route) =>
    route.request().method() === 'PUT' ? route.fulfill({ status: 500 }) : route.continue(),
  );
  await drag('05', { x: 900, y: 600 });
  const fail = page.getByTestId('save-error');
  await expect(fail).toBeVisible();
  await expect(fail).toContainText('Не сохранено — нет связи');
  await page.waitForTimeout(1500);
  await expect(fail).toBeVisible();
  // «Повторить» — без нового изменения: связь вернулась — сохранилось, строка ушла.
  await page.unroute('**/api/state');
  const saved = page.waitForResponse(
    (r) => r.url().endsWith('/api/state') && r.request().method() === 'PUT' && r.ok(),
  );
  await page.getByTestId('save-retry').click();
  await saved;
  await expect(fail).toBeHidden();
  const at = must(await sheet(page, '05').boundingBox(), 'лист 05');
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  expect(Math.round(must(await sheet(page, '05').boundingBox(), 'лист 05').x)).toBe(
    Math.round(at.x),
  );
});

test('IN-E: вещь в руках — «ESC Стол / вещь» вместо ✕, подсказки мыши внизу справа; кнопки верхней строки на месте; путь кладёт вещь', async ({
  page,
}) => {
  // Путь и подсказки вещи в руках — в своей единице (uv), строки кнопок — в единицах комнаты (US-B).
  const { vp, u, uv } = unit(page);
  await takeDevice(page, '47');
  const held = page.getByTestId('held');
  await expect(held).toBeVisible();
  const path = page.getByTestId('held-close');
  await expect(path).toHaveText(/^ESC\s*Стол\s*\/\s*\S/);
  await expect(path).toHaveAccessibleName('Положить (Esc)');
  const p = must(await path.boundingBox(), 'путь');
  expect(p.x).toBeLessThan(40 * u);
  expect(p.y).toBeGreaterThanOrEqual(60 * u);
  expect(p.y + p.height).toBeLessThanOrEqual(60 * u + 52 * uv);
  expect(
    Math.abs(
      (await path.evaluate((el) => Number.parseFloat(getComputedStyle(el).fontSize))) - 17 * uv,
    ),
  ).toBeLessThan(0.5);
  // ✕ у вещи нет.
  await expect(held.getByRole('button', { name: 'Закрыть', exact: true })).toHaveCount(0);
  await expect(held.getByText('✕')).toHaveCount(0);
  // Подсказки — мелко, внизу справа, не кнопки.
  const hints = held.getByTestId('mouse-hints');
  await expect(hints.locator('li')).toHaveText(['Вращать', 'Ближе', 'Как было']);
  await expect(hints.getByRole('button')).toHaveCount(0);
  const h = must(await hints.boundingBox(), 'подсказки');
  expect(h.x + h.width / 2).toBeGreaterThan(vp.width / 2);
  expect(h.y + h.height / 2).toBeGreaterThan(vp.height / 2);
  // Верхняя строка не спрятана: «Меню» и «Поиск» видны и нажимаются.
  await expect(page.getByTestId('menu-tab')).toBeVisible();
  await expect(page.getByTestId('search-tab')).toBeVisible();
  // Экран вплотную (DV-B2): поверх экрана ничего — пути и подсказок нет; подпись внизу слева,
  // «▼ Отодвинуть» по центру нижней строки; экран — между строками кнопок.
  await page.getByTestId('device-use').click();
  const screen = page.getByTestId('laptop-view');
  await expect(screen).toBeVisible();
  await expect(held.locator('.h1-path')).toHaveCount(0);
  await expect(held.getByTestId('mouse-hints')).toHaveCount(0);
  await expect(page.getByTestId('held-where')).toHaveText(/^Ноутбук\s*Экран$/);
  const back = page.getByTestId('held-close');
  await expect(back).toHaveText(/^▼\s*Отодвинуть$/);
  const b = must(await back.boundingBox(), 'кнопка');
  expect(Math.abs(b.x + b.width / 2 - vp.width / 2)).toBeLessThan(3);
  expect(b.y).toBeGreaterThanOrEqual(vp.height - 60 * u - 1);
  await expect
    .poll(async () => {
      const s = must(await screen.boundingBox(), 'экран');
      return s.y >= 60 * u - 1 && s.y + s.height <= vp.height - 60 * u + 1;
    })
    .toBe(true);
  // «Отодвинуть» — снова вещь в руках с путём; путь — «положить».
  await back.click();
  await expect(screen).toBeHidden();
  await expect(path).toHaveAccessibleName('Положить (Esc)');
  await path.click();
  await expect(held).toBeHidden();
});

test('ST-3b: игра не загрузилась — «Нет связи с сервером [Повторить]»; «Повторить» загружает дело', async ({
  page,
}) => {
  expectErrors();
  await page.route('**/api/state', (route) =>
    route.request().method() === 'GET' ? route.fulfill({ status: 503 }) : route.continue(),
  );
  await page.reload();
  const line = page.getByTestId('no-link');
  await expect(line).toBeVisible({ timeout: 20_000 });
  await expect(line).toContainText('Нет связи с сервером');
  await page.unroute('**/api/state');
  await line.getByRole('button', { name: 'Повторить' }).click();
  await expect(page.getByTestId('room')).toBeVisible();
});
