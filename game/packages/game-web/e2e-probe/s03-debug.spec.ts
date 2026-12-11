import { expect, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/** Этап 3, подгонка: слои телефона, зоны щелчка и заслонки — рамками поверх кадра комнаты. */
test('подгонка: рамки слоёв телефона и зон щелчка', async ({ page }, info) => {
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 20_000,
  });
  await page.waitForTimeout(3000);
  await page.addStyleTag({
    content:
      '.dp-spot{outline:1px solid #f33;background:rgba(255,0,0,.15)!important}.desk-hotspots>*{outline:1px solid #3f3!important}',
  });
  await shot(page, info, '3', 'dbg_desk');
  await page.getByTestId('desk-phone').click();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-spot', 'phone');
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
  await page.waitForTimeout(300);
  await shot(page, info, '3', 'dbg_phone');
  const boxes = await page.evaluate(() =>
    [...document.querySelectorAll('.dp-spot')].map((e) => {
      const r = e.getBoundingClientRect();
      return `${(e as HTMLElement).dataset.testid} ${Math.round(r.left)},${Math.round(r.top)} ${Math.round(r.width)}x${Math.round(r.height)}`;
    }),
  );
  console.log(boxes.join('\n'));
});
