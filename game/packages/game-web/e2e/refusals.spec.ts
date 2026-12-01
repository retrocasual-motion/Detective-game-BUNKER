import type { Page, Route } from '@playwright/test';
import { expect, expectErrors, fillVerdict, must, test } from './fixtures.ts';

/**
 * Отказы, которых раньше не касался ни один тест (RV-84): сервер не ответил — игра говорит об этом
 * и даёт повторить, а не молчит и не теряет вещь. Сбой — обрыв запроса, как пропавшая сеть.
 */

/** Оборвать запрос к адресу, пока `when` подходит к телу запроса. */
async function cut(page: Page, path: string, when: (body: string) => boolean = () => true) {
  const handler = (route: Route) =>
    when(route.request().postData() ?? '') ? route.abort('failed') : route.continue();
  await page.route(`**${path}`, handler);
  return () => page.unroute(`**${path}`, handler);
}

test('«Решить дело»: сервер не ответил — сказано прямо, кнопка на месте; со второго раза — предупреждение', async ({
  page,
}) => {
  expectErrors();
  const restore = await cut(page, '/api/action', (b) => b.includes('РЕШИТЬ'));
  await page.getByTestId('solve-case').click();
  await expect(page.getByTestId('solve-error')).toBeVisible();
  await expect(page.getByTestId('solve-warning')).toHaveCount(0);
  await expect(page.getByTestId('solve-case')).toBeEnabled();
  await restore();
  await page.getByTestId('solve-case').click();
  await expect(page.getByTestId('solve-warning')).toBeVisible();
  await expect(page.getByTestId('solve-error')).toHaveCount(0);
});

test('заключение: отправка не дошла — «Не отправлено», ответы целы; повтор — ответ бюро', async ({
  page,
}) => {
  expectErrors();
  await page.getByTestId('solve-case').click();
  await page.getByTestId('solve-continue').click();
  await expect(page.getByTestId('verdict-folder')).toBeVisible();
  await fillVerdict(page);
  const a = await cut(page, '/api/verdict');
  const b = await cut(page, '/api/case');
  await page.getByTestId('verdict-send').click();
  await expect(page.getByTestId('verdict-error')).toContainText('Не отправлено');
  await expect(page.getByTestId('verdict-send')).toBeEnabled();
  await a();
  await b();
  await page.getByTestId('verdict-send').click();
  await expect(page.getByTestId('verdict-result-next')).toBeVisible();
});

test('диск в дисковод: сервер не ответил — «Лоток не открылся», диск на столе; повтор — компьютер', async ({
  page,
}) => {
  expectErrors();
  await page.getByTestId('server-disc').click();
  await page.getByTestId('disc-envelope-open').dispatchEvent('click');
  await page.keyboard.press('Escape');
  const disc = page.getByTestId('server-disc-out');
  await expect(disc).toBeVisible();
  const drag = async () => {
    const d = must(await disc.boundingBox(), 'диск на столе');
    const drive = must(await page.getByTestId('disc-drive').boundingBox(), 'дисковод');
    await page.mouse.move(d.x + d.width / 2, d.y + d.height / 2);
    await page.mouse.down();
    await page.mouse.move(drive.x + drive.width / 2, drive.y + drive.height / 2, { steps: 10 });
    await page.mouse.up();
  };
  const restore = await cut(page, '/api/action', (body) => body.includes('вставить'));
  await drag();
  await expect(page.getByTestId('drive-refused')).toContainText('Лоток не открылся');
  await expect(page.getByTestId('computer')).toHaveCount(0);
  await expect(disc).toBeVisible();
  await restore();
  await expect(page.getByTestId('drive-refused')).toHaveCount(0, { timeout: 5000 });
  await drag();
  await expect(page.getByTestId('computer')).toBeVisible({ timeout: 10_000 });
});
