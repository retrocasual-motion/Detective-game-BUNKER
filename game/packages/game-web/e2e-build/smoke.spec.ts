import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { expect, type Page, test } from '@playwright/test';
import { ANSWERS } from '../e2e/answers.ts';

/**
 * Дымовой прогон против собранной игры (RV-77; `playwright.build.config.ts`): сборка `vite build`,
 * сервер в рабочем режиме. Служебных маршрутов нет — всё как игрок: меню, клавиатура, мышь.
 * Одно общее дело (AUTH=off) — тесты идут по порядку и продолжают друг друга.
 */
test.describe.configure({ mode: 'serial' });

async function enter(page: Page) {
  // Сервер слушает сразу, база готова чуть позже.
  await expect
    .poll(async () => (await page.request.get('/api/health')).status(), { timeout: 60_000 })
    .toBe(200);
  await page.goto('/');
  await expect(page.getByTestId('main-menu')).toBeVisible();
  await page.getByTestId('menu-continue').click();
  await expect(page.getByTestId('room')).toBeVisible();
  // Дело общее и помнит вид — к столу.
  const room = page.locator('[data-view]').first();
  if ((await room.getAttribute('data-view')) !== 'desk') {
    await page.keyboard.press('ArrowDown');
    await expect(room).toHaveAttribute('data-view', 'desk');
  }
}

test('игра открывается: меню → стол; без ошибок в консоли; служебных маршрутов нет', async ({
  page,
}) => {
  const errors: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text());
  });
  page.on('pageerror', (e) => errors.push(e.message));
  await enter(page);
  // Служебная строка и маршруты разработки в сборке отсутствуют.
  await expect(page.getByTestId('dev-line')).toHaveCount(0);
  expect((await page.request.post('/api/dev/delivery')).status()).toBe(404);
  // Холст стола нарисован (WebGL поднялся в сборке).
  await expect(page.locator('.desk3d canvas')).toBeVisible();
  expect(errors.filter((e) => !/favicon|404/.test(e))).toEqual([]);
});

test('лист со стола с клавиатуры: письмо бюро читается', async ({ page }) => {
  await enter(page);
  const key = page.getByTestId('desk-key-01');
  await expect(key).toBeAttached();
  await key.focus();
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('viewer')).toContainText('Дело возобновлено');
  // Закрыли — прочитанное на стене; дождаться сохранения дела.
  const saved = page.waitForResponse(
    (r) => r.url().includes('/api/state') && r.request().method() === 'PUT',
  );
  await page.keyboard.press('Escape');
  await saved;
  await expect(page.getByTestId('viewer')).toBeHidden();
});

test('прочитанное — на стене и после перезагрузки там же', async ({ page }) => {
  await enter(page);
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('wall-01')).toBeVisible();
  await page.reload();
  await page.getByTestId('menu-continue').click();
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('wall-01')).toBeVisible();
});

test('компьютер следователя: браузер открывает сайт дела', async ({ page }) => {
  await enter(page);
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await page.getByTestId('lap-icon-Браузер').dblclick();
  await page.getByTestId('pc-url').fill('vaultline-program.com');
  await page.getByTestId('pc-url').press('Enter');
  await expect(page.getByTestId('pc-web').getByTestId('site')).toHaveAttribute(
    'data-domain',
    'vaultline-program.com',
  );
});

test('закрытого материала нет в ответе сервера и в файлах сборки (P-10)', async ({ page }) => {
  await enter(page);
  const ids = ((await (await page.request.get('/api/materials')).json()) as { id: string }[]).map(
    (m) => m.id,
  );
  // Вещдоки — после звонка (SD5-A), закрытое — после действий.
  expect(ids).not.toContain('47');
  expect(ids).not.toContain('L946');
  // Любой путь страницы — та же игра (index.html); правил и закрытого в ответе нет.
  for (const path of ['/server.json', '/packages/content/dist/server.json'])
    expect(await (await page.request.get(path)).text()).not.toContain('"rules"');
});

test('в собранной игре нет ответов дела (P-10, RV-83): ни в одном файле сборки', async () => {
  const dist = join(import.meta.dirname, '../dist');
  const files = (dir: string): string[] =>
    readdirSync(dir).flatMap((f) => {
      const p = join(dir, f);
      return statSync(p).isDirectory() ? files(p) : /\.(js|html|css|json)$/.test(f) ? [p] : [];
    });
  const all = files(dist);
  expect(all.length).toBeGreaterThan(0);
  const found = all.flatMap((f) => {
    const text = readFileSync(f, 'utf8').toLowerCase();
    return ANSWERS.filter((a) => text.includes(a.toLowerCase())).map(
      (a) => `${f.slice(dist.length + 1)}: ${a}`,
    );
  });
  expect(found).toEqual([]);
});
