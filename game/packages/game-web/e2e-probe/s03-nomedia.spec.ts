import { expect, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/** Этап 3: без медиа (нет кадров комнаты) — серая заглушка, как раньше; запуск с пустым MEDIA_DIR. */
test('без кадров комнаты: стол, доска, телефон', async ({ page }, info) => {
  await expect(page.getByTestId('scene')).toHaveAttribute('data-frames', 'off', {
    timeout: 20_000,
  });
  await page.waitForTimeout(1500);
  await shot(page, info, '3', 'nomedia_desk');
  await page.getByTestId('nav-up').click();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-spot', 'wall');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
  await shot(page, info, '3', 'nomedia_wall');
  await page.getByTestId('nav-down').click();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
  await page.getByTestId('desk-phone').click();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-spot', 'phone');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
  await page.waitForTimeout(300);
  await shot(page, info, '3', 'nomedia_phone');
});
