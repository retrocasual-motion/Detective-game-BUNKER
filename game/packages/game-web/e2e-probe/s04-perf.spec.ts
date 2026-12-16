import { expect, test } from '../e2e/fixtures.ts';

/** Этап 4: сколько стоит кадр с живыми частями (шаг между кадрами страницы, пока идёт трубка и цепочка). */
test('цена кадра: цепочка качается, трубка идёт', async ({ page }) => {
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 20_000,
  });
  await page.waitForTimeout(3500);
  const gaps = (ms: number) =>
    page.evaluate(
      (dur) =>
        new Promise<number[]>((done) => {
          const t: number[] = [];
          const t0 = performance.now();
          const tick = (now: number) => {
            t.push(now);
            if (now - t0 < dur) requestAnimationFrame(tick);
            else done(t.slice(1).map((v, i) => Math.round(v - (t[i] ?? v))));
          };
          requestAnimationFrame(tick);
        }),
      ms,
    );
  const stat = (g: number[]) => {
    const s = [...g].sort((a, b) => a - b);
    return `кадров ${g.length}, медиана ${s[Math.floor(s.length / 2)]} мс, худший ${s.at(-1)} мс`;
  };
  console.log('покой:', stat(await gaps(1000)));
  await page.getByTestId('lamp-chain').hover();
  const p = gaps(2500);
  await page.getByTestId('lamp-chain').click();
  console.log('цепочка:', stat(await p));
  await page.getByTestId('desk-phone').click();
  await expect(page.getByTestId('scene')).toHaveAttribute('data-spot', 'phone', { timeout: 15000 });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
  const q = gaps(800);
  await page.getByTestId('dp-handset').click();
  console.log('трубка у телефона:', stat(await q));
});
