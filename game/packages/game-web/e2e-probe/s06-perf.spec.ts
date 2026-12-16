import type { Page } from '@playwright/test';
import { deskSettled, expect, test } from '../e2e/fixtures.ts';

/**
 * Этап 6: цена кадра стола с моделями устройств и время переключения лампы. С `PROBE_GPU=1` — на
 * видеокарте машины, без него — программная отрисовка (как в CI).
 */
const gaps = (page: Page, ms: number) =>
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

test('цена кадра стола: наведение на вещи, протяжка листа, лампа', async ({ page }) => {
  test.setTimeout(300_000);
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 20_000,
  });
  await deskSettled(page);
  const canvas = page.locator('.desk3d canvas');
  for (const id of ['24', '47', '48', '49', '50'])
    await expect(canvas).toHaveAttribute(`data-dev${id}`, /low|code|box/, { timeout: 120_000 });
  await page.waitForTimeout(3000);
  console.log(
    'видеокарта:',
    await page.evaluate(() => {
      const gl = document.createElement('canvas').getContext('webgl2');
      const ext = gl?.getExtension('WEBGL_debug_renderer_info');
      return ext ? gl?.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'нет';
    }),
  );
  console.log('покой:', stat(await gaps(page, 1000)));
  type Desk = { grab(id: string): { x: number; y: number } | null };
  const at = (id: string) =>
    page.evaluate((i) => (window as unknown as { __desk: Desk }).__desk.grab(i), id);
  // Наведение: мышь идёт по вещам — стол перерисовывается.
  const pts = [];
  for (const id of ['47', '48', '24', '49', '50', '15']) {
    const q = await at(id);
    if (q) pts.push(q);
  }
  const hover = gaps(page, 3000);
  for (let k = 0; k < 3; k++) for (const q of pts) await page.mouse.move(q.x, q.y, { steps: 8 });
  console.log('наведение на вещи:', stat(await hover));
  // Протяжка газеты.
  const n = await at('15');
  if (n) {
    await page.mouse.move(n.x, n.y);
    await page.mouse.down();
    const drag = gaps(page, 2000);
    await page.mouse.move(n.x + 200, n.y - 20, { steps: 40 });
    await page.mouse.move(n.x, n.y, { steps: 40 });
    console.log('протяжка листа:', stat(await drag));
    await page.mouse.up();
  }
  await page.waitForTimeout(1500);
  for (const to of ['off', 'on']) {
    const t0 = Date.now();
    await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
    await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', to, { timeout: 60_000 });
    console.log(`лампа → ${to}: ${Date.now() - t0} мс`);
    console.log('свет меняется:', stat(await gaps(page, 1500)));
    await page.mouse.move(5, 5);
    await page.waitForTimeout(1500);
  }
});
