import type { Page } from '@playwright/test';
import { deskSettled, expect, roomShown, savedPut, spotTag, takeDevice, test } from './fixtures.ts';

/**
 * Вид вещей стола (прогон, этап 6; T-38): изъятые устройства лежат моделями — теми же, что в руках;
 * листы с готовой картинкой — картинкой; диск — моделью. Нет файлов (CI, чужая машина) — те же вещи
 * кодом: игра работает так же. Нет видеокарты (эти проверки идут с программной отрисовкой) —
 * устройства простыми формами (`soft.ts`); модели здесь включаются настройкой разработки. Сам вид
 * сверяется по снимкам на видеокарте (`e2e-probe/s06-desk.spec.ts`).
 */

const DEVS = ['24', '47', '48', '49', '50'];
const canvas = (page: Page) => page.locator('.desk3d canvas');
/** Есть ли у сервера файл (папка медиа): от этого зависит, картинкой вещь или кодом. */
const has = async (page: Page, url: string) => (await page.request.get(url)).status() === 200;
/** Модели на столе и без видеокарты (настройка разработки) — и страница заново. */
async function withModels(page: Page) {
  await page.evaluate(() => localStorage.setItem('bunker.deskModels', '1'));
  await page.reload();
  await roomShown(page);
  await deskSettled(page);
  for (const id of DEVS)
    await expect(canvas(page)).toHaveAttribute(`data-dev${id}`, /^(low|code)$/, {
      timeout: 120_000,
    });
}

test.describe('устройства и диск', () => {
  test('изъятые устройства на столе — модели вещей; взяли в руки и положили — модель на месте', async ({
    page,
  }) => {
    test.setTimeout(300_000);
    await withModels(page);
    await takeDevice(page, '49');
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /диктофон/i);
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toHaveCount(0);
    await expect(canvas(page)).toHaveAttribute('data-dev49', /^(low|code)$/);
    // Вещь по-прежнему берётся со стола.
    await takeDevice(page, '48');
    await expect(page.getByTestId('held')).toBeVisible();
  });

  test('нет видеокарты — устройства простыми формами: берутся и кладутся так же', async ({
    page,
  }) => {
    await page.evaluate(() => localStorage.setItem('bunker.deskModels', '0'));
    await page.reload();
    await roomShown(page);
    await deskSettled(page);
    for (const id of DEVS) await expect(canvas(page)).toHaveAttribute(`data-dev${id}`, 'box');
    await takeDevice(page, '50');
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Радиопост/);
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toHaveCount(0);
    await expect(canvas(page)).toHaveAttribute('data-dev50', 'box');
  });

  test('лампу погасили и зажгли — устройства на столе остаются', async ({ page }) => {
    test.setTimeout(300_000);
    await withModels(page);
    const scene = page.getByTestId('scene');
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(scene).toHaveAttribute('data-lamp', 'off', { timeout: 60_000 });
    for (const id of DEVS)
      await expect(canvas(page)).toHaveAttribute(`data-dev${id}`, /^(low|code)$/);
    await takeDevice(page, '24');
    await expect(page.getByTestId('held')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toHaveCount(0);
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(scene).toHaveAttribute('data-lamp', 'on', { timeout: 60_000 });
  });

  test('диск вынули из конверта — на столе он лежит моделью (нет карт — как раньше) и снова берётся в руки', async ({
    page,
  }) => {
    test.setTimeout(180_000);
    await deskSettled(page);
    await page.getByTestId('server-disc').click();
    await expect(page.getByTestId('held')).toBeVisible();
    await page.getByTestId('disc-envelope-open').dispatchEvent('click');
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/, {
      timeout: 20_000,
    });
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toHaveCount(0);
    await expect(page.getByTestId('server-disc-out')).toBeVisible();
    // Карты диска есть — он лежит моделью; нет — как раньше, нарисованным в кадре стола.
    if (await has(page, '/api/media/disc-top'))
      await expect(canvas(page)).toHaveAttribute('data-disc', 'model', { timeout: 30_000 });
    else await expect(canvas(page)).not.toHaveAttribute('data-disc', /.*/);
    await page.getByTestId('server-disc-out').click();
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/, {
      timeout: 20_000,
    });
  });
});

test.describe('листы', () => {
  // Новое дело, как у игрока: папки закрыты.
  test.use({ sealed: true });

  test('лист с готовой картинкой лежит на столе картинкой (нет файла — текстом); остальные — как были', async ({
    page,
  }) => {
    test.setTimeout(180_000);
    const saved = savedPut(page);
    await spotTag(page, 'protocols').click();
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /^Папка/);
    await page.getByTestId('envelope-open').dispatchEvent('click');
    await expect(page.getByTestId('viewer')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('viewer')).toBeHidden();
    await saved;
    await deskSettled(page);
    // Протокол 32 — с картинкой листа; файл отдаётся по самому материалу (P-10).
    const picture = await has(page, '/api/media/sheet-32');
    await expect(canvas(page)).toHaveAttribute('data-sheet32', picture ? 'picture' : 'text', {
      timeout: 30_000,
    });
    // У листа без картинки отметки нет: он нарисован текстом, как раньше.
    await expect(canvas(page)).not.toHaveAttribute('data-sheet31', /.*/);
    // Лист с картинкой читается так же: щелчок — просмотрщик.
    const at = await page.evaluate(() =>
      (
        window as unknown as { __desk: { grab(id: string): { x: number; y: number } | null } }
      ).__desk.grab('32'),
    );
    if (at) {
      await page.mouse.click(at.x, at.y);
      await expect(page.getByTestId('viewer')).toBeVisible();
    }
    // После перезагрузки — так же.
    await page.keyboard.press('Escape');
    await page.reload();
    await roomShown(page);
    await deskSettled(page);
    await expect(canvas(page)).toHaveAttribute('data-sheet32', picture ? 'picture' : 'text', {
      timeout: 30_000,
    });
  });
});
