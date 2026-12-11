import { deskSettled, expect, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

type Hook = {
  grab(id: string): { x: number; y: number } | null;
  motion(): { id: string; mode: string; cx: number; cz: number; cy: number }[];
  pieces(): { id: string; x: number; z: number; w: number; d: number; rot: number }[];
  blocked(): { x: number; z: number; w: number; d: number; rot: number }[];
};

/** Этап 3: где лежат изъятые устройства и листы на столе кадра и видна ли у каждого точка захвата. */
test('стол кадра: устройства и листы — места и точки захвата', async ({ page }, info) => {
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 20_000,
  });
  await deskSettled(page);
  await page.waitForTimeout(1500);
  const state = await page.evaluate(() => {
    const d = (window as unknown as { __desk?: Hook }).__desk;
    if (!d) return 'нет __desk';
    const rows = d.motion().map((m) => {
      const g = d.grab(m.id);
      return `${m.id} ${m.mode} мир ${m.cx},${m.cz},${m.cy} захват ${g ? `${Math.round(g.x)},${Math.round(g.y)}` : 'нет'}`;
    });
    const f = (n: number) => n.toFixed(3);
    const pcs = d
      .pieces()
      .map((q) => `вещь ${q.id}: x ${f(q.x)} z ${f(q.z)} ${f(q.w)}×${f(q.d)} rot ${f(q.rot)}`);
    const bl = d
      .blocked()
      .map((q) => `занято: x ${f(q.x)} z ${f(q.z)} ${f(q.w)}×${f(q.d)} rot ${f(q.rot)}`);
    return [...rows, ...pcs, ...bl].join('\n');
  });
  console.log(state);
  console.log(
    `scene: ${await page.getByTestId('scene').getAttribute('data-frames')} окно ${JSON.stringify(page.viewportSize())}`,
  );
  await shot(page, info, '3', 'desk_things');
});
