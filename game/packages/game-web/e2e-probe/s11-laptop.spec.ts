import type { Page } from '@playwright/test';
import { expect, must, takeDevice, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 11 (VISUAL_RUN): экраны ноутбука 47 (`LAPTOP_SCREEN_TASK.md`). Виды для сверки с образцами
 * `design_ui/pc/`: `S22_BG-3`, `S22_hint`, `S22_wrong` (вход), `S34_C1-m1` (цвет ОС), `S27_C-1-wide`
 * (обои), `S28_IC-C2` (значки), `S29_W1…W4` (окна), `S31_SHEET`, `S31_BR`, `S31_LAP`, `S31_PC`.
 */
/** Прогон без медиа (`MEDIA_DIR` — пустая папка) — в свою папку: фон входа — градиент. */
const STAGE = process.env.MEDIA_DIR ? '11/nomedia' : '11';
const KEY = [2, 4, 8, 6];
/** Без видеокарты переход камеры идёт секундами. */
const REST_MS = Number(process.env.PROBE_REST ?? 2500);

async function laptopUp(page: Page) {
  await takeDevice(page, '47');
  await expect(page.getByTestId('held')).toBeVisible();
  const canvas = page.locator('.held canvas');
  await expect(canvas).toHaveAttribute('data-prop', /:(full|code)$/, { timeout: 60_000 });
  await expect(canvas).toHaveAttribute('data-lid', 'open', { timeout: 30_000 });
  await page.waitForTimeout(1500);
}
async function toScreen(page: Page) {
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('laptop-view')).toBeVisible();
  await page.waitForTimeout(REST_MS);
}

async function dots(page: Page) {
  return page.evaluate(() =>
    Object.fromEntries(
      [...document.querySelectorAll<SVGElement>('[data-testid^="laptop-dot-"]')].map((el) => {
        const b = el.getBoundingClientRect();
        return [
          el.dataset.testid?.slice('laptop-dot-'.length),
          { x: b.x + b.width / 2, y: b.y + b.height / 2 },
        ];
      }),
    ),
  );
}
async function draw(page: Page, path: number[], up = true) {
  const places = await dots(page);
  const at = (n: number) => must(places[String(n)], `точка ${n}`);
  const first = at(path[0] ?? 1);
  await page.mouse.move(first.x, first.y);
  await page.mouse.down();
  for (const n of path.slice(1)) await page.mouse.move(at(n).x, at(n).y, { steps: 4 });
  if (up) await page.mouse.up();
}
async function unlock(page: Page) {
  await draw(page, KEY);
  await expect(page.getByTestId('laptop-desktop')).toBeVisible();
  await page.waitForTimeout(500);
}
const icon = (page: Page, name: string) => page.getByTestId(`lap-icon-${name}`);
const closeAll = async (page: Page) => {
  for (let k = 0; k < 8 && (await page.locator('.lap-win .lap-x').count()); k++)
    await page.locator('.lap-win .lap-x').last().click();
};

test('вход: в руках, экран, подсказка, ключ, неверный ключ, пауза', async ({ page }, info) => {
  await laptopUp(page);
  await shot(page, info, STAGE, 'held');
  await toScreen(page);
  await shot(page, info, STAGE, 'lock');
  await page.getByTestId('laptop-hint').click();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'lock_hint');
  await draw(page, [1, 2, 5, 8], false);
  await shot(page, info, STAGE, 'lock_draw');
  await page.mouse.up();
  // Дрожь сетки при неверном ключе — серией.
  await burst(page, info, STAGE, 'lock_wrong', 12, 40);
  await page.waitForTimeout(1500);
  await draw(page, [1, 2, 3, 6]);
  await page.waitForTimeout(1500);
  await draw(page, [1, 2, 3, 6]);
  await page.waitForTimeout(700);
  await shot(page, info, STAGE, 'lock_pause');
});

test('рабочий стол, меню, проводник, свойства, проигрыватель', async ({ page }, info) => {
  await laptopUp(page);
  await toScreen(page);
  await unlock(page);
  await shot(page, info, STAGE, 'desk');
  await page.getByTestId('lap-startbtn').click();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'start');
  await page.getByTestId('lap-startbtn').click();
  await icon(page, 'Тревога').dblclick();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'explorer');
  const take1 = page.getByTestId('lap-file-vneshnee_take1.wav');
  await take1.click({ button: 'right' });
  await page.waitForTimeout(150);
  await shot(page, info, STAGE, 'explorer_menu');
  await page.getByTestId('lap-props').click();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'props');
  await page.getByTestId('lap-props-ok').click();
  await take1.dblclick();
  await page.waitForTimeout(2500);
  await shot(page, info, STAGE, 'player');
  await closeAll(page);
  await page.getByTestId('lap-pin-explorer').click();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'explorer_desk');
  await page.getByTestId('os-tree-Корзина').click();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'trash');
});

test('окна: блокнот, таблица, документ, личные дела, принтер', async ({ page }, info) => {
  await laptopUp(page);
  await toScreen(page);
  await unlock(page);
  await icon(page, 'Доклад_Р.txt').dblclick();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'notepad');
  await closeAll(page);
  await icon(page, 'Отчёты').dblclick();
  await page.getByTestId('lap-file-расходы_объект_2008-2009.xls').dblclick();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'sheet');
  await page.locator('[data-testid^="lap-sheettab-"]').nth(1).click();
  await page.waitForTimeout(200);
  await shot(page, info, STAGE, 'sheet_tab2');
  await closeAll(page);
  await icon(page, 'Регламент_2009.doc').dblclick();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'doc');
  await closeAll(page);
  await icon(page, 'Личные дела VL-31').dblclick();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'people');
  await closeAll(page);
  await icon(page, 'Принтер').dblclick();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'printer');
  await closeAll(page);
  await icon(page, 'Сохранённое').dblclick();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'saved_folder');
  await page.locator('[data-testid^="lap-file-"]').first().dblclick();
  await page.waitForTimeout(600);
  await shot(page, info, STAGE, 'saved_page');
});

test('браузер: закладки, вкладки, сайт; приветствие', async ({ page }, info) => {
  await laptopUp(page);
  await toScreen(page);
  await unlock(page);
  await page.getByTestId('lap-pin-browser').click();
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'browser_blank');
  await page.getByTestId('lap-fav-aspen-bank.com').click();
  await page.waitForTimeout(900);
  await page.getByTestId('lap-tab-add').click();
  await page.getByTestId('lap-fav-vaultline-program.com').click();
  await page.waitForTimeout(900);
  await page.getByTestId('lap-tab-add').click();
  await page.getByTestId('lap-fav-blackwood-chronicle.com').click();
  await page.waitForTimeout(900);
  await shot(page, info, STAGE, 'browser_tabs');
  await page.getByTestId('lap-tab-1').click();
  await page.waitForTimeout(400);
  await shot(page, info, STAGE, 'browser_bank');
  await page.waitForTimeout(600);
  await page.keyboard.press('Escape');
  await page.waitForTimeout(REST_MS);
  await shot(page, info, STAGE, 'held_desk');
  await page.keyboard.press('Escape');
  await page.waitForTimeout(1500);
  await laptopUp(page);
  await shot(page, info, STAGE, 'held_welcome');
  await toScreen(page);
  await shot(page, info, STAGE, 'welcome');
});

test('проводник компьютера (ART-103, S31_PC) и панель задач (ART-104)', async ({ page }, info) => {
  const r = await page.request.post('/api/dev/action-line', {
    data: { line: 'ОСМОТР | 52__конверт_прил_7_сервер.md | вставить диск в дисковод' },
  });
  expect(r.ok()).toBe(true);
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await page.waitForTimeout(REST_MS);
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await page.waitForTimeout(REST_MS);
  await page.locator('.lap-win .lap-x').first().click();
  await icon(page, 'Материалы программы').dblclick();
  await page.getByTestId('pc-view-table').click();
  await page.waitForTimeout(300);
  await page.getByTestId('pc-file-14#1').click({ button: 'right' });
  await page.waitForTimeout(150);
  await shot(page, info, STAGE, 'pc_explorer_menu');
  await page.getByTestId('pc-menu-props').click();
  await page.waitForTimeout(600);
  await shot(page, info, STAGE, 'pc_explorer_props');
  await page.getByTestId('pc-props-ok').click();
  await page.getByTestId('pc-view-tiles').click();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'pc_explorer_tiles');
  await page.getByTestId('os-up').click();
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'pc_explorer_desk');
});

/** Сдвиг сетки по кадрам после неверного ключа: px по горизонтали от места покоя. */
async function shakeTrace(page: Page) {
  await page.evaluate(() => {
    const w = window as unknown as { __shake?: number[] };
    w.__shake = [];
    const el = document.querySelector('[data-testid="laptop-pattern"]');
    if (!el) return;
    const rest = el.getBoundingClientRect().x;
    let seen = false;
    const tick = () => {
      const on = el.classList.contains('lap-pattern-wrong');
      if (on) seen = true;
      if (seen) w.__shake?.push(Math.round((el.getBoundingClientRect().x - rest) * 10) / 10);
      if ((w.__shake?.length ?? 0) < 40) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
  await draw(page, [1, 2, 3, 6]);
  await expect(page.getByTestId('laptop-lock-msg')).toHaveText('Неверный ключ');
  await page.waitForTimeout(900);
  return page.evaluate(() => (window as unknown as { __shake?: number[] }).__shake ?? []);
}

test('движение: дрожь сетки при неверном ключе — по кадрам; с «Уменьшить движение» сетка стоит', async ({
  page,
}, info) => {
  await laptopUp(page);
  await toScreen(page);
  const moving = await shakeTrace(page);
  console.log(`[${info.project.name}] дрожь, px по кадрам:`, moving.join(' '));
  expect(moving.length).toBeGreaterThanOrEqual(12);
  expect(Math.max(...moving.map(Math.abs))).toBeGreaterThan(2);
  // Без скачков: сосед от соседа — не дальше размаха дрожи; в конце — на месте.
  expect(Math.abs(moving[moving.length - 1] ?? 9)).toBeLessThan(0.6);
  // «Уменьшить движение» — своя настройка игры (RM-A), читается при загрузке страницы.
  await page.evaluate(() => localStorage.setItem('bunker.reduceMotion', '1'));
  await page.reload();
  await expect(page.getByTestId('room')).toBeVisible();
  await laptopUp(page);
  await toScreen(page);
  const still = await shakeTrace(page);
  console.log(`[${info.project.name}] с уменьшенным движением:`, still.join(' '));
  expect(Math.max(...still.map(Math.abs))).toBeLessThan(0.6);
});

test('лампа погашена: ноутбук в руках и экран вплотную', async ({ page }, info) => {
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off');
  await page.waitForTimeout(1500);
  await laptopUp(page);
  await shot(page, info, STAGE, 'lampoff_held');
  await toScreen(page);
  await shot(page, info, STAGE, 'lampoff_lock');
  await unlock(page);
  await shot(page, info, STAGE, 'lampoff_desk');
});
