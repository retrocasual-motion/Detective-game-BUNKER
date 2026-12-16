import type { Page } from '@playwright/test';
import { expect, frames, must, takeDevice, test } from './fixtures.ts';

/**
 * Ручка-диктофон 49 — модель в руках (прогон «вид игры», этап 5;
 * `design/props-web/pen49/VSCODE_TASK.md`): три кнопки нажимают на самой ручке — это тот же плеер,
 * что и строка под ней; действие — при отпускании на месте, сдвиг — поворот вещи; пока запись
 * идёт, на ручке горит лампочка. Работает и без файлов вещи (CI): модель рисуется кодом.
 */
const canvas = (page: Page) => page.locator('.held canvas');

async function penUp(page: Page) {
  await takeDevice(page, '49');
  await expect(page.getByTestId('held')).toBeVisible();
  await expect(canvas(page)).toHaveAttribute('data-prop', /^pen-49:(low|full|code)$/, {
    timeout: 30_000,
  });
}

/** Где на экране кнопка ручки: середина её отметки (стоит на самой кнопке). */
async function keyAt(page: Page, id: string) {
  let last = { x: -1, y: -1 };
  await expect
    .poll(
      async () => {
        await frames(page);
        const b = must(await page.getByTestId(id).boundingBox(), id);
        const now = { x: b.x + b.width / 2, y: b.y + b.height / 2 };
        const still = Math.hypot(now.x - last.x, now.y - last.y) < 0.5;
        last = now;
        return still;
      },
      { intervals: [150] },
    )
    .toBe(true);
  return last;
}

test('кнопки на самой ручке: пуск — лампочка и плеер под ручкой; вперёд и назад — запись', async ({
  page,
}) => {
  await penUp(page);
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'off');
  // В руках: пуск на корпусе — ручка вплотную, под ней плеер, запись идёт.
  const play = await keyAt(page, 'pen-play');
  await page.mouse.click(play.x, play.y);
  await expect(page.getByTestId('pen-view')).toBeVisible();
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', 'pen');
  await expect(page.getByTestId('media-play')).toHaveAttribute('aria-label', 'Пауза');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'on');
  await expect(page.getByTestId('media-name')).toContainText('1 из 7');
  await expect(page.getByTestId('media-time')).not.toHaveText('0:00 / 0:25');
  // Вперёд на корпусе — следующая запись; плеер под ручкой показывает её же.
  const next = await keyAt(page, 'pen-next');
  await page.mouse.click(next.x, next.y);
  await expect(page.getByTestId('media-name')).toContainText('2 из 7');
  await page.mouse.click(next.x, next.y);
  await expect(page.getByTestId('media-name')).toContainText('3 из 7');
  // Назад в начале записи — предыдущая.
  const prev = await keyAt(page, 'pen-prev');
  await page.mouse.click(prev.x, prev.y);
  await expect(page.getByTestId('media-name')).toContainText('2 из 7');
  // Пауза на корпусе — лампочка гаснет; кнопка плеера — та же запись.
  const play2 = await keyAt(page, 'pen-play');
  await page.mouse.click(play2.x, play2.y);
  await expect(page.getByTestId('media-play')).toHaveAttribute('aria-label', 'Воспроизведение');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'off');
  await page.getByTestId('media-play').click();
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'on');
});

test('ведение с кнопки — поворот ручки, запись не меняется; Esc — в руках, ещё Esc — на стол', async ({
  page,
}) => {
  await penUp(page);
  const next = await keyAt(page, 'pen-next');
  await page.mouse.move(next.x, next.y);
  await page.mouse.down();
  await page.mouse.move(next.x + 40, next.y + 12, { steps: 5 });
  await page.mouse.up();
  // Не нажатие: ручка осталась в руках, плеер не открылся.
  await expect(page.getByTestId('pen-view')).toHaveCount(0);
  await expect(page.getByTestId('held')).toHaveAttribute('data-focus', '');
  await page.keyboard.press('r');
  // Щелчок по корпусу — вплотную; запись — первая, стоит.
  await page.getByTestId('device-use').click();
  await expect(page.getByTestId('pen-view')).toBeVisible();
  await expect(page.getByTestId('media-name')).toContainText('1 из 7');
  await expect(canvas(page)).toHaveAttribute('data-lamp', 'off');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('pen-view')).toHaveCount(0);
  await expect(page.getByTestId('held')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeHidden();
});

test('с клавиатуры: кнопки ручки в руках — Enter; вплотную — кнопки плеера', async ({ page }) => {
  await penUp(page);
  await page.getByTestId('pen-next').press('Enter');
  await expect(page.getByTestId('pen-view')).toBeVisible();
  await expect(page.getByTestId('media-name')).toContainText('2 из 7');
  // Вплотную отметки кнопок для клавиатуры скрыты: те же кнопки — у плеера.
  await expect(page.getByTestId('pen-next')).toHaveAttribute('aria-hidden', 'true');
  await page.getByTestId('media-fwd').press('Enter');
  await expect(page.getByTestId('media-name')).toContainText('3 из 7');
});
