import type { Page } from '@playwright/test';
import { deskSettled, expect, must, takeDevice, test, toWall } from '../e2e/fixtures.ts';

/**
 * Этап 14 (VISUAL_RUN, раздел 6 п. 4): скорость и вес на этом компьютере — время кадра в комнате, у
 * доски, с вещью в руках; объём скачивания при первом входе; оценка видеопамяти по размерам
 * загруженных картинок. С `PROBE_GPU=1` — на видеокарте машины.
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
  const p95 = s[Math.floor(s.length * 0.95)];
  return `кадров ${g.length}, медиана ${s[Math.floor(s.length / 2)]} мс, 95 % — ${p95} мс, худший ${s.at(-1)} мс`;
};

/**
 * Что страница скачала с сервера игры (`/api/…`): число файлов и мегабайты по видам; картинки —
 * ещё и в точках, для оценки видеопамяти. Код страницы здесь не считается: в пробе он идёт
 * несжатым из сервера разработки, его вес — в выводе `pnpm build`.
 */
type Seen = Map<string, { size: number; type: string }>;
function watch(page: Page): Seen {
  const seen: Seen = new Map();
  page.on('response', async (r) => {
    const u = new URL(r.url());
    if (!u.pathname.startsWith('/api/')) return;
    try {
      const body = await r.body();
      seen.set(u.pathname + u.search, {
        size: body.length,
        type: r.headers()['content-type'] ?? '',
      });
    } catch {
      // ответ без тела (перенаправление, отмена)
    }
  });
  return seen;
}
async function weight(page: Page, seen: Seen) {
  const mb = (n: number) => Math.round((n / 1048576) * 10) / 10;
  const by: Record<string, { files: number; size: number }> = {};
  const pics: string[] = [];
  let net = 0;
  for (const [url, r] of seen) {
    net += r.size;
    const kind = url.startsWith('/api/room')
      ? 'комната'
      : url.startsWith('/api/prop')
        ? 'модели вещей'
        : url.startsWith('/api/media')
          ? 'медиа дела'
          : 'данные';
    const b = by[kind] ?? { files: 0, size: 0 };
    by[kind] = b;
    b.files += 1;
    b.size += r.size;
    if (r.type.startsWith('image/')) pics.push(url);
  }
  const px = await page.evaluate(async (urls) => {
    let n = 0;
    for (const u of urls) {
      try {
        const b = await createImageBitmap(await (await fetch(u)).blob());
        n += b.width * b.height;
        b.close();
      } catch {
        // не картинка или уже недоступна
      }
    }
    return n;
  }, pics);
  return {
    files: seen.size,
    netMb: mb(net),
    by: Object.fromEntries(
      Object.entries(by).map(([k, v]) => [k, `${v.files} шт., ${mb(v.size)} МБ`]),
    ),
    images: pics.length,
    megapixels: Math.round(px / 1e6),
    // RGBA и цепочка уменьшенных копий (×1,33) — как если бы все картинки лежали в видеопамяти.
    vramMb: mb(px * 4 * 1.33),
  };
}

async function turn(page: Page) {
  const v = must(page.viewportSize());
  const x0 = v.width * 0.5 - 330;
  const y0 = v.height * 0.5 + 250;
  await page.mouse.move(x0, y0);
  await page.mouse.down();
  await page.mouse.move(x0 + 260, y0 - 40, { steps: 60 });
  await page.mouse.move(x0, y0, { steps: 60 });
  await page.mouse.up();
}

test('скорость и вес: комната, доска, вещи в руках', async ({ page }) => {
  test.setTimeout(600_000);
  // Страница уже открыта заготовкой теста — открыть заново, считая всё скачанное.
  const seen = watch(page);
  await page.reload();
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 60_000,
  });
  await deskSettled(page);
  const canvas = page.locator('.desk3d canvas');
  for (const id of ['24', '47', '48', '49', '50'])
    await expect(canvas).toHaveAttribute(`data-dev${id}`, /low|code|box/, { timeout: 120_000 });
  await page.waitForTimeout(4000);
  console.log(
    'видеокарта:',
    await page.evaluate(() => {
      const gl = document.createElement('canvas').getContext('webgl2');
      const ext = gl?.getExtension('WEBGL_debug_renderer_info');
      return ext ? gl?.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'нет';
    }),
    JSON.stringify(page.viewportSize()),
  );
  console.log(
    'первый вход (комната показана, вещи стола загружены):',
    JSON.stringify(await weight(page, seen)),
  );
  console.log('комната, покой:', stat(await gaps(page, 1500)));

  // Наведение на вещи стола и протяжка листа.
  type Desk = { grab(id: string): { x: number; y: number } | null };
  const at = (id: string) =>
    page.evaluate((i) => (window as unknown as { __desk: Desk }).__desk.grab(i), id);
  const pts = [];
  for (const id of ['47', '48', '24', '49', '50', '15']) {
    const q = await at(id);
    if (q) pts.push(q);
  }
  const hover = gaps(page, 3000);
  for (let k = 0; k < 3; k++) for (const q of pts) await page.mouse.move(q.x, q.y, { steps: 8 });
  console.log('комната, наведение на вещи:', stat(await hover));
  const n = await at('15');
  if (n) {
    await page.mouse.move(n.x, n.y);
    await page.mouse.down();
    const drag = gaps(page, 2000);
    await page.mouse.move(n.x + 200, n.y - 20, { steps: 40 });
    await page.mouse.move(n.x, n.y, { steps: 40 });
    console.log('комната, протяжка листа:', stat(await drag));
    await page.mouse.up();
  }
  await page.waitForTimeout(1000);

  // К доске и обратно: первый переход и второй.
  for (const k of [1, 2]) {
    const go = gaps(page, 1600);
    const t0 = Date.now();
    await toWall(page);
    console.log(`переход к доске №${k}: ${Date.now() - t0} мс;`, stat(await go));
    const v = must(page.viewportSize());
    const hoverWall = gaps(page, 2000);
    for (let i = 0; i < 4; i++) {
      await page.mouse.move(v.width * 0.25, v.height * 0.4, { steps: 12 });
      await page.mouse.move(v.width * 0.75, v.height * 0.6, { steps: 12 });
    }
    console.log(`у доски №${k}, мышь по листам:`, stat(await hoverWall));
    const back = gaps(page, 1600);
    await page.keyboard.press('ArrowDown');
    await expect(page.getByTestId('scene')).toHaveAttribute('data-view', 'desk');
    await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
    console.log(`переход к столу №${k}:`, stat(await back));
  }

  // Вещи в руках: взять, повертеть, отложить.
  for (const [id, name] of [
    ['47', 'ноутбук'],
    ['48', 'телефон'],
    ['24', 'камера'],
    ['50', 'стойка'],
    ['49', 'ручка'],
  ] as const) {
    const t0 = Date.now();
    await takeDevice(page, id);
    await expect(page.locator('.held canvas')).toHaveAttribute('data-prop', /:(full|code)$/, {
      timeout: 120_000,
    });
    const ready = Date.now() - t0;
    await page.waitForTimeout(1200);
    const g = gaps(page, 2600);
    await turn(page);
    console.log(`в руках ${name}: до чистовой модели ${ready} мс; вращение:`, stat(await g));
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toHaveCount(0);
    await page.waitForTimeout(800);
  }
  console.log(
    'после обхода (доска и пять вещей в руках):',
    JSON.stringify(await weight(page, seen)),
  );
});
