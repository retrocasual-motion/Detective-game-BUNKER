import type { Page } from '@playwright/test';
import { expect, must, test, toWall } from './fixtures.ts';

/** Действие через служебную строку разработки (E2-CHECK-A). */
async function run(page: Page, line: string) {
  const input = page.getByTestId('dev-line-input');
  if (!(await input.isVisible())) await page.getByTestId('dev-line-tab').click();
  await input.fill(line);
  await page.getByTestId('dev-line-run').click();
  await expect(page.getByTestId('dev-line-log').locator('li').first()).toContainText(line);
}

const close = (page: Page) => page.getByTestId('dev-line-tab').click();

test('служебная строка: действие проходит через движок, ответ правила виден', async ({ page }) => {
  await run(page, 'АДРЕС | браузер | google.com');
  await expect(page.getByTestId('dev-line-log').locator('li').first()).toContainText('отказ');
  await expect(page.getByTestId('dev-line-log')).toContainText('Страница не найдена');
});

test('пустой лоток «Входящие» на столе — без писем', async ({ page }) => {
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · пусто');
  await expect(page.locator('[data-testid^="inbox-L"]')).toHaveCount(0);
});

test('открытое ложится во «Входящие» на столе: письмо стоит; прочитали и закрыли — висит на стене (ART-83)', async ({
  page,
}) => {
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await close(page);
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · 1');
  // На стене его нет, пока игрок не повесит.
  await expect(page.getByTestId('wall-L945')).toHaveCount(0);
  await page.getByTestId('inbox-L945').click();
  const viewer = page.getByTestId('viewer');
  await expect(viewer).toContainText('Aspen Bank');
  // Кнопки «Повесить на стену» у листа нет; одно письмо — полосы серии тоже нет.
  await expect(page.getByTestId('viewer-to-wall')).toHaveCount(0);
  await expect(viewer.getByRole('button', { name: /на стену/i })).toHaveCount(0);
  await expect(page.getByTestId('desk-run')).toHaveCount(0);
  await expect(page.getByTestId('viewer-close')).toHaveText(/^ESC\s*Стол\s*\//);
  // Пока лист открыт — на стене не видно; закрыли — появился и светится (правка автора 10.11).
  await expect(page.getByTestId('wall-L945')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('wall-L945')).toHaveAttribute('data-found', 'true');
  await expect(page.getByTestId('inbox-L945')).toHaveCount(0);
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · пусто');
  await toWall(page);
  await expect(page.getByTestId('wall-L945')).toBeInViewport();
});

test('BT-A: «▼ На стол» у письма из «Входящих» — письмо остаётся на столе в лотке, на стену не уходит', async ({
  page,
}) => {
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await close(page);
  await page.getByTestId('inbox-L945').click();
  await expect(page.getByTestId('viewer')).toContainText('Aspen Bank');
  const put = page.getByTestId('desk-keep');
  await expect(put).toHaveText(/^▼\s*На стол$/);
  // Внизу слева, на нижней строке кнопок.
  const vp = must(page.viewportSize(), 'окно');
  const box = must(await put.boundingBox(), 'кнопка');
  expect(box.x).toBeLessThan(vp.width / 4);
  expect(box.y + box.height / 2).toBeGreaterThan(vp.height - 64);
  await put.click();
  // Последний лист серии — просмотрщик закрылся; письмо в лотке, на стене его нет.
  await expect(page.getByTestId('viewer')).toBeHidden();
  await expect(page.getByTestId('inbox-L945')).toBeVisible();
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · 1');
  await toWall(page);
  await expect(page.getByTestId('wall-L945')).toHaveCount(0);
});

test('письмо из «Входящих» можно мышкой перетащить прямо на доску за столом', async ({ page }) => {
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await close(page);
  const letter = await page.getByTestId('inbox-L945').boundingBox();
  if (!letter) throw new Error('нет письма');
  await page.mouse.move(letter.x + letter.width / 2, letter.y + 8);
  await page.mouse.down();
  await page.mouse.move(683, 200, { steps: 8 });
  await expect(page.getByTestId('drag-ghost')).toHaveClass(/ghost-ok/);
  await page.mouse.up();
  await expect(page.getByTestId('viewer')).toBeHidden();
  await expect(page.getByTestId('inbox-L945')).toHaveCount(0);
  await toWall(page);
  await expect(page.getByTestId('wall-L945')).toBeInViewport();
});

test('письмо, отпущенное мимо доски, остаётся в лотке', async ({ page }) => {
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await close(page);
  const letter = await page.getByTestId('inbox-L945').boundingBox();
  if (!letter) throw new Error('нет письма');
  await page.mouse.move(letter.x + letter.width / 2, letter.y + 8);
  await page.mouse.down();
  await page.mouse.move(683, 720, { steps: 8 });
  await page.mouse.up();
  await expect(page.getByTestId('inbox-L945')).toBeVisible();
});

test('лист со стены ни «На стену», ни «▼ На стол» не предлагает', async ({ page }) => {
  await toWall(page);
  await page.getByTestId('wall-01').click({ position: { x: 25, y: 24 } });
  await expect(page.getByTestId('viewer')).toBeVisible();
  await expect(page.getByTestId('viewer-to-wall')).toHaveCount(0);
  await expect(page.getByTestId('desk-keep')).toHaveCount(0);
});

test('у стены записка о поступлении ведёт к столу', async ({ page }) => {
  await toWall(page);
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await close(page);
  const note = page.getByTestId('arrival-note');
  await expect(note).toContainText('Поступило во «Входящие» на столе: Увеличение: вещи Д. Миллера');
  await note.click();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
  await expect(page.getByTestId('inbox-L945')).toBeVisible();
});

test('после перезагрузки непрочитанное стоит в лотке', async ({ page }) => {
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await page.waitForTimeout(500);
  await page.reload();
  await expect(page.getByTestId('inbox-L945')).toBeVisible();
});

test('до открытия закрытого материала его текста нет в браузере (P-10)', async ({ page }) => {
  const materials = (await (await page.request.get('/api/materials')).json()) as { id: string }[];
  expect(materials.some((m) => m.id.startsWith('L'))).toBe(false);
  await expect(page.locator('body')).not.toContainText('Запросы документов');
});

test('RD-A, ND-A: «Входящие» читаются подряд — «Входящие N из M»; закрыли — прочитанное на стене, непрочитанное в лотке', async ({
  page,
}) => {
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await run(page, 'ОСМОТР | 46__вещи_Э_Пирс.md | увеличить');
  await close(page);
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · 2');
  await page.getByTestId('inbox-L946').click();
  await expect(page.getByTestId('desk-run-count')).toHaveText('Входящие 1 из 2');
  // Первое письмо прочитали и закрыли, второе не открывали: первое — на стене, второе — в лотке.
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · 1');
  await expect(page.getByTestId('inbox-L946')).toHaveCount(0);
  await expect(page.getByTestId('wall-L946')).toHaveAttribute('data-found', 'true');
  await expect(page.getByTestId('inbox-L945')).toBeVisible();
});

test('BT-A: во «Входящих» «▼ На стол» кладёт письмо обратно и сразу даёт следующее; закрыли — прочитанное на стене', async ({
  page,
}) => {
  await run(page, 'ОСМОТР | 45__вещи_Д_Миллер.md | увеличить');
  await run(page, 'ОСМОТР | 46__вещи_Э_Пирс.md | увеличить');
  await close(page);
  await page.getByTestId('inbox-L946').click();
  await expect(page.getByTestId('desk-run-count')).toHaveText('Входящие 1 из 2');
  await page.getByTestId('desk-keep').click();
  // Сразу пришло следующее.
  await expect(page.getByTestId('desk-run-count')).toHaveText('Входящие 2 из 2');
  await expect(page.getByTestId('viewer')).toContainText('Aspen Bank');
  await page.keyboard.press('Escape');
  // L946 положили на стол — в лотке; L945 прочитали — на стене.
  await expect(page.getByTestId('inbox-tray')).toHaveText('Входящие · 1');
  await expect(page.getByTestId('inbox-L946')).toBeVisible();
  await expect(page.getByTestId('wall-L945')).toHaveAttribute('data-found', 'true');
  await expect(page.getByTestId('wall-L946')).toHaveCount(0);
});
