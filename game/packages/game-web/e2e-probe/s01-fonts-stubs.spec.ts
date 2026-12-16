import { expect, takeDevice, test, toWall } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/** Этап 1: шрифты F-A и заглушки Z-B — снимки для сверки с `design_ui/pc/S60_F-A.png`, `S61_Z-B.png`. */
test('стол, стена, меню — шрифт интерфейса', async ({ page }, info) => {
  await shot(page, info, '01', 'desk');
  await toWall(page);
  await shot(page, info, '01', 'wall');
  await page.getByTestId('menu-tab').click();
  await shot(page, info, '01', 'menu');
});

// С этапа 10 фильм 13 — не лист на стене, а запись на компьютере следователя: он стоит на паузе в
// проигрывателе, когда к компьютеру подходят впервые (T-42).
test('плеер фильма 13 — кадр-заглушка', async ({ page }, info) => {
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await expect(page.locator('.lap-win').first()).toBeVisible();
  await page.waitForTimeout(900);
  await shot(page, info, '01', 'player13');
});

test('компьютер следователя и сервер — шрифты ОС и терминала', async ({ page }, info) => {
  await page.getByTestId('computer-monitor').click();
  await expect(page.getByTestId('pc-desktop')).toBeVisible();
  await page.getByTestId('lap-icon-Браузер').dblclick();
  await page.waitForTimeout(400);
  await shot(page, info, '01', 'pc');
});

test('ноутбук, телефон, камера — шрифт ОС', async ({ page }, info) => {
  for (const id of ['47', '48', '24']) {
    await takeDevice(page, id);
    await expect(page.getByTestId('held')).toBeVisible();
    await page.waitForTimeout(700);
    await shot(page, info, '01', `held${id}`);
    const use = page.getByTestId('device-use');
    if (await use.count()) {
      await use.first().click();
      await page.waitForTimeout(900);
      await shot(page, info, '01', `screen${id}`);
      await page.keyboard.press('Escape');
    }
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toHaveCount(0);
  }
});
