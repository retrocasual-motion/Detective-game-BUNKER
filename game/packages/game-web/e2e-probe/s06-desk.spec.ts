import type { Page } from '@playwright/test';
import { deskSettled, expect, test } from '../e2e/fixtures.ts';
import { burst, shot } from './shot.ts';

/**
 * Этап 6 (VISUAL_RUN): свет вещей стола с карты, устройства лёжа моделями, листы. Виды для сверки с
 * лёгкой страницей демо (`lite.html`) при горящей и погашенной лампе.
 */
const STAGE = '06';
const DEVS = ['24', '47', '48', '49', '50'];

async function ready(page: Page) {
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 20_000,
  });
  await deskSettled(page);
  const canvas = page.locator('.desk3d canvas');
  for (const id of DEVS)
    await expect(canvas).toHaveAttribute(`data-dev${id}`, /low|code|box/, { timeout: 60_000 });
  await page.waitForTimeout(2500);
}

async function lampOff(page: Page) {
  await page.getByTestId('lamp-chain').click({ position: { x: 29, y: 12 } });
  // Без видеокарты кадр стола с моделями — полсекунды: свет меняется дольше.
  await expect(page.getByTestId('scene')).toHaveAttribute('data-lamp', 'off', { timeout: 60_000 });
  await page.waitForTimeout(2500);
}

function logs(page: Page) {
  const out: string[] = [];
  page.on('console', (m) => {
    if (m.type() === 'warning' || m.type() === 'error') out.push(`${m.type()}: ${m.text()}`);
  });
  page.on('pageerror', (e) => out.push(`pageerror: ${e.message}`));
  return out;
}

test('стол: свет вещей с карты, устройства лёжа — лампа горит и погашена', async ({
  page,
}, info) => {
  test.setTimeout(480_000);
  const out = logs(page);
  await ready(page);
  console.log(
    'модели, м:',
    JSON.stringify(
      await page.evaluate(() =>
        (window as unknown as { __deskDevs?: () => unknown }).__deskDevs?.(),
      ),
    ),
  );
  await shot(page, info, STAGE, 'desk_on');
  await lampOff(page);
  await shot(page, info, STAGE, 'desk_off');
  console.log(`консоль:\n${[...new Set(out)].join('\n')}`);
});

type Item = { id: string; x?: number; z?: number; rot?: number; layer: number };
type Piece = { id: string; x: number; z: number; w: number; d: number; rot: number };
type Desk = {
  grab(id: string): { x: number; y: number } | null;
  pieces(): Piece[];
};

/** Листы со стены — на стол в названные места (как если бы игрок разложил их сам). */
async function layOut(page: Page, items: Item[]) {
  await page.evaluate(async (list) => {
    const path = '/src/store.ts';
    const m = (await import(/* @vite-ignore */ path)) as {
      useGame: {
        getState(): {
          updateState(
            fn: (s: { wall: { items: { id: string }[] }; desk?: Item[] }) => unknown,
          ): void;
        };
      };
    };
    const ids = new Set(list.map((i) => i.id));
    m.useGame.getState().updateState((s) => ({
      ...s,
      wall: { ...s.wall, items: s.wall.items.filter((w) => !ids.has(w.id)) },
      desk: [...(s.desk ?? []).filter((d) => !ids.has(d.id)), ...list],
    }));
  }, items);
  await page.waitForTimeout(600);
  await deskSettled(page);
  await page.waitForTimeout(2500);
}

const desk = <T>(page: Page, fn: (d: Desk) => T) =>
  page.evaluate(`(${fn.toString()})(window.__desk)`) as Promise<T>;

const SHEETS: Item[] = [
  { id: '11', x: -0.62, z: 0.72, rot: 0.08, layer: 21 },
  { id: '30', x: -0.36, z: 0.74, rot: -0.06, layer: 22 },
  { id: '32', x: 0.36, z: 0.73, rot: 0.1, layer: 23 },
  { id: '51', x: 0.6, z: 0.78, rot: -0.14, layer: 24 },
];

test('стол: листы дела картинками — рельеф и тень, лампа горит и погашена', async ({
  page,
}, info) => {
  test.setTimeout(480_000);
  const out = logs(page);
  await ready(page);
  await layOut(page, SHEETS);
  console.log('листы:', JSON.stringify(await desk(page, (d) => d.pieces().map((q) => q.id))));
  await shot(page, info, STAGE, 'sheets_on');
  const vp = page.viewportSize() ?? { width: 1366, height: 768 };
  const low = {
    x: 0,
    y: Math.round(vp.height * 0.6),
    width: vp.width,
    height: Math.round(vp.height * 0.4),
  };
  await shot(page, info, STAGE, 'sheets_on_crop', low);
  await lampOff(page);
  await shot(page, info, STAGE, 'sheets_off');
  await shot(page, info, STAGE, 'sheets_off_crop', low);
  console.log(`консоль:\n${[...new Set(out)].join('\n')}`);
});

test('стол: лист приподнят мышью и лист на устройстве — по кадрам', async ({ page }, info) => {
  test.setTimeout(480_000);
  const out = logs(page);
  await ready(page);
  await layOut(page, SHEETS);
  // Подъём: нажали и держим — лист идёт вверх; отпустили — ложится.
  const at = await desk(page, (d) => d.grab('30'));
  if (!at) throw new Error('листа 30 нет на столе');
  await page.mouse.move(at.x, at.y);
  await page.waitForTimeout(300);
  await shot(page, info, STAGE, 'lift_hover');
  await page.mouse.down();
  await page.mouse.move(at.x + 6, at.y - 4, { steps: 3 });
  await burst(page, info, STAGE, 'lift_up', 12, 40);
  await page.mouse.move(at.x + 90, at.y - 30, { steps: 12 });
  await shot(page, info, STAGE, 'lift_carry');
  await page.mouse.up();
  await burst(page, info, STAGE, 'lift_down', 12, 40);
  // Лист на устройстве: 32 — поверх телефона 48.
  const ph = await desk(page, (d) => d.pieces().find((q) => q.id === '48') ?? null);
  if (!ph) throw new Error('телефона 48 нет на столе');
  await layOut(page, [{ id: '32', x: ph.x + 0.03, z: ph.z + 0.05, rot: 0.2, layer: 40 }]);
  await shot(page, info, STAGE, 'drape_on');
  await lampOff(page);
  await shot(page, info, STAGE, 'drape_off');
  console.log(`консоль:\n${[...new Set(out)].join('\n')}`);
});

test('диск «Прил. 7»: на столе и в руках — лампа горит и погашена', async ({ page }, info) => {
  test.setTimeout(480_000);
  const out = logs(page);
  await ready(page);
  await page.getByTestId('server-disc').click();
  await expect(page.getByTestId('held')).toBeVisible();
  await page.getByTestId('disc-envelope-open').dispatchEvent('click');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/, { timeout: 20_000 });
  await page.waitForTimeout(2500);
  await shot(page, info, STAGE, 'disc_hands_on');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toHaveCount(0);
  await expect(page.getByTestId('server-disc-out')).toBeVisible();
  await page.waitForTimeout(2500);
  console.log('диск на столе:', await page.locator('.desk3d canvas').getAttribute('data-disc'));
  await shot(page, info, STAGE, 'disc_desk_on');
  await lampOff(page);
  await shot(page, info, STAGE, 'disc_desk_off');
  await page.getByTestId('server-disc-out').click();
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/, { timeout: 20_000 });
  await page.waitForTimeout(2500);
  await shot(page, info, STAGE, 'disc_hands_off');
  console.log(`консоль:\n${[...new Set(out)].join('\n')}`);
});
