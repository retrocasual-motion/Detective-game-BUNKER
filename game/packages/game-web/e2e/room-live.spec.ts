import type { Page } from '@playwright/test';
import { expect, must, test } from './fixtures.ts';

/**
 * Живые части комнаты (T-36; прогон «вид игры», этап 4): цепочка лампы, лоток дисковода, лампа
 * вызова, трубка и кнопки телефона, письма лотка «Входящие». Что с ними сейчас — крючок проверок
 * `__roomLive()`; он есть и без кадров комнаты (CI), поэтому ход проверяется в обоих случаях, а то,
 * что части нарисованы в кадре, — когда кадры загрузились.
 */
interface Live {
  chain: { pull: number; th: number };
  drive: { out: number; disc: boolean; led: boolean; land?: number };
  ring: number;
  inbox: number;
  hs: number;
  press: Record<string, number>;
  on: boolean;
}
type Sample = Live & { t: number; lamp: string };
type Hook = { __roomLive(f?: Partial<Live> | null): Live | null };

const scene = (page: Page) => page.getByTestId('scene');
const live = async (page: Page) =>
  must(
    await page.evaluate(() => (window as unknown as Hook).__roomLive()),
    'состояние живых частей',
  );
const force = (page: Page, f: Partial<Live> | null) =>
  page.evaluate((v) => {
    (window as unknown as Hook).__roomLive(v);
  }, f);

async function ready(page: Page): Promise<'on' | 'off'> {
  await expect(scene(page)).not.toHaveAttribute('data-frames', 'wait', { timeout: 20_000 });
  return (await scene(page).getAttribute('data-frames')) as 'on' | 'off';
}

async function phoneUp(page: Page) {
  await page.getByTestId('desk-phone').click();
  await expect(scene(page)).toHaveAttribute('data-spot', 'phone', { timeout: 15_000 });
  await expect(scene(page)).toHaveAttribute('data-moving', 'false');
}

/**
 * Записать ход: состояние живых частей каждые несколько мс, пока идёт `act` и ещё `ms` после.
 * Не по кадрам страницы: под нагрузкой кадр может быть редким, а короткое состояние — пропасть.
 */
async function record(page: Page, ms: number, act: () => Promise<void>): Promise<Sample[]> {
  await page.evaluate(() => {
    const w = window as unknown as Hook & {
      __rec: unknown[];
      __recT: number;
      __recT0: number;
      __recDown: number;
    };
    w.__rec = [];
    const t0 = performance.now();
    w.__recT0 = t0;
    // Миг нажатия мыши — по часам страницы (до того, как нажатие дошло до игры).
    window.addEventListener(
      'pointerdown',
      () => {
        w.__recDown = performance.now();
      },
      { capture: true, once: true },
    );
    w.__recT = window.setInterval(() => {
      const s = w.__roomLive();
      const lamp = document.querySelector('.scene')?.getAttribute('data-lamp') ?? '';
      if (s) w.__rec.push({ ...s, t: performance.now() - t0, lamp });
    }, 4);
  });
  await act();
  await page.waitForTimeout(ms);
  return page.evaluate(() => {
    const w = window as unknown as { __rec: Sample[]; __recT: number };
    window.clearInterval(w.__recT);
    return w.__rec;
  });
}

/** Когда в последней записи нажали мышь — на той же шкале, что `t` у замеров. */
const pressedAt = (page: Page) =>
  page.evaluate(() => {
    const w = window as unknown as { __recT0: number; __recDown: number };
    return w.__recDown - w.__recT0;
  });

/** Сумма яркости заднего холста под вещью (по её зоне щелчка): меняется, когда вещь нарисована иначе. */
async function inkUnder(page: Page, testId: string): Promise<number> {
  const b = must(await page.getByTestId(testId).boundingBox(), testId);
  return page.evaluate(
    ([x, y, w, h]) => {
      const c = must(document.querySelector<HTMLCanvasElement>('canvas.scene-decor'), 'холст');
      const g = must(c.getContext('2d'), 'холст 2d');
      const k = c.width / window.innerWidth;
      const d = g.getImageData(
        Math.round(x * k),
        Math.round(y * k),
        Math.max(1, Math.round(w * k)),
        Math.max(1, Math.round(h * k)),
      ).data;
      let sum = 0;
      for (let i = 0; i < d.length; i += 4) sum += (d[i] ?? 0) + (d[i + 1] ?? 0) + (d[i + 2] ?? 0);
      return sum / (d.length / 4) / 3;

      function must<T>(v: T | null | undefined, what: string): T {
        if (v == null) throw new Error(`нет: ${what}`);
        return v;
      }
    },
    [b.x, b.y, b.width, b.height] as const,
  );
}

test('телефон: «Сброс» стирает весь номер, «Стереть» — знак; трубка и кнопки — в живых частях', async ({
  page,
}) => {
  await ready(page);
  await phoneUp(page);
  await expect(page.getByTestId('dp-lcd')).toContainText('Сброс');
  for (const d of '5551') await page.getByTestId(`dp-key-${d}`).click();
  await expect(page.getByTestId('dp-number')).toHaveText('5551');
  await page.getByTestId('dp-erase').click();
  await expect(page.getByTestId('dp-number')).toHaveText('555');
  // Сброс (решение автора 10.12, V1-A) — весь номер разом; кнопка на мгновение утоплена.
  const rec = await record(page, 400, () => page.getByTestId('dp-reset').click());
  await expect(page.getByTestId('dp-number')).toHaveText('—');
  expect(Math.max(...rec.map((s) => s.press.reset ?? 0))).toBe(1);
  expect((await live(page)).press.reset ?? 0).toBe(0);
  // Пустой номер сбрасывать нечем — экранчик не меняется; набор идёт дальше.
  await page.getByTestId('dp-reset').click();
  await expect(page.getByTestId('dp-number')).toHaveText('—');
  await page.getByTestId('dp-key-7').click();
  await expect(page.getByTestId('dp-number')).toHaveText('7');
  // Трубка: «уменьшить движение» — сразу снята, сразу лежит.
  const up = await record(page, 300, () => page.getByTestId('dp-handset').click());
  expect(new Set(up.map((s) => s.hs))).toEqual(new Set([0, 1]));
  // Положили — лежит.
  await page.getByTestId('dp-handset').click();
  await expect.poll(async () => (await live(page)).hs).toBe(0);
});

test('части нарисованы в кадре: лоток, трубка, письма, лампа вызова меняют кадр стола', async ({
  page,
}) => {
  const mode = await ready(page);
  const s = await live(page);
  // Писем в кадре — сколько в лотке (не больше шести).
  const tag = (await page.getByTestId('inbox-tray').locator('.device-tag').textContent()) ?? '';
  const n = Number(/\d+/.exec(tag)?.[0] ?? 0);
  expect(s.inbox).toBe(Math.min(6, n));
  expect(s.ring).toBe(0);
  test.skip(mode === 'off', 'кадров комнаты нет (CI): рисовать нечего');
  // Картинки участков догружаются — ждём, пока кадр сменится.
  await expect.poll(async () => (await live(page)).on, { timeout: 20_000 }).toBe(true);
  for (const [id, f] of [
    ['disc-drive', { drive: { out: 1, disc: true, led: true } }],
    ['desk-phone', { hs: 1 }],
    ['desk-phone', { ring: 1 }],
    ['inbox-tray', { inbox: s.inbox === 6 ? 0 : 6 }],
    ['lamp-chain', { chain: { pull: 1, th: 0.14 } }],
  ] as const) {
    await force(page, null);
    await page.waitForTimeout(150);
    const was = await inkUnder(page, id);
    await force(page, f);
    await expect
      .poll(async () => Math.abs((await inkUnder(page, id)) - was), {
        message: `${id}: ${JSON.stringify(f)}`,
        timeout: 15_000,
      })
      .toBeGreaterThan(0.15);
  }
  await force(page, null);
});

test.describe('с движением', () => {
  test.use({ reducedMotion: 'no-preference' });

  test('цепочка: наведение — подаётся; щелчок — рывок до конца, свет, возврат и качание', async ({
    page,
  }) => {
    await ready(page);
    const chain = page.getByTestId('lamp-chain');
    await chain.hover();
    await expect.poll(async () => (await live(page)).chain.pull).toBeCloseTo(0.15, 3);
    const rec = await record(page, 3500, () => chain.click());
    await expect(scene(page)).toHaveAttribute('data-lamp', 'off');
    const pulls = rec.map((s) => s.chain.pull);
    const ths = rec.map((s) => s.chain.th);
    // Дотянута до щелчка; свет сменился, когда цепочка была внизу.
    expect(Math.max(...pulls)).toBe(1);
    const flip = must(
      rec.find((s) => s.lamp === 'off'),
      'свет не сменился',
    );
    expect(flip.chain.pull).toBeGreaterThan(0.9);
    // Качнулась в обе стороны и встала; под мышью — чуть подана.
    expect(Math.min(...ths)).toBeLessThan(-0.005);
    expect(Math.max(...ths)).toBeGreaterThan(0.002);
    expect(Math.max(...ths.map(Math.abs))).toBeLessThan(0.14);
    const end = must(rec.at(-1), 'запись');
    expect(end.chain.th).toBe(0);
    expect(end.chain.pull).toBeCloseTo(0.15, 3);
    // Возврат не мгновенный: от щелчка до покоя — не меньше 0,2 с (держит, пока меняется свет, и 130 мс назад).
    const back = must(
      rec.find((s) => s.t > flip.t && s.chain.pull < 0.16),
      'цепочка не вернулась',
    );
    expect(back.t - flip.t).toBeGreaterThan(200);
    // Увели мышь — цепочка отпущена.
    await page.mouse.move(30, 300);
    await expect.poll(async () => (await live(page)).chain.pull).toBe(0);
  });

  test('цепочку тянут: идёт за рукой вниз и вбок; не дотянули — возвращается, свет прежний', async ({
    page,
  }) => {
    await ready(page);
    const b = must(await page.getByTestId('lamp-chain').boundingBox(), 'цепочка');
    const [x, y] = [b.x + b.width / 2, b.y + Math.min(8, b.height / 2)];
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x + 70, y + 12, { steps: 6 });
    await expect.poll(async () => (await live(page)).chain.pull).toBeCloseTo(0.3, 2);
    // Вбок — не дальше предела, плавно (в руке не раскачивается).
    await expect.poll(async () => (await live(page)).chain.th).toBeGreaterThan(0.12);
    expect((await live(page)).chain.th).toBeLessThanOrEqual(0.1401);
    const rec = await record(page, 4500, () => page.mouse.up());
    await expect(scene(page)).toHaveAttribute('data-lamp', 'on');
    expect(rec.every((s) => s.lamp === 'on')).toBe(true);
    // Отпущена: качнулась через отвес и встала.
    expect(Math.min(...rec.map((s) => s.chain.th))).toBeLessThan(-0.01);
    expect(must(rec.at(-1), 'запись').chain.th).toBe(0);
    // Дотянули — щелчок.
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x, y + 30, { steps: 5 });
    await page.mouse.up();
    await expect(scene(page)).toHaveAttribute('data-lamp', 'off');
  });

  test('трубка идёт около 0,3 с; кнопка уходит вниз и возвращается', async ({ page }) => {
    await ready(page);
    await phoneUp(page);
    const up = await record(page, 900, () => page.getByTestId('dp-handset').click());
    const pressed = await pressedAt(page);
    expect(up.some((s) => s.hs === 0)).toBe(true);
    const first1 = must(
      up.find((s) => s.hs === 1),
      'трубка не снялась',
    );
    // Ход идёт по времени, а не по кадрам: быстрее 0,29 с не бывает. Отсчёт — от нажатия, а не от
    // последнего замера с лежащей трубкой: первый кадр хода на медленной машине приходит на десятки
    // миллисекунд позже нажатия, и замер между ними ещё видит трубку на рычаге — «ход» выходил короче
    // настоящего (CI, шестой запуск: 276 и 284 мс).
    expect(first1.t - pressed).toBeGreaterThan(285);
    expect(first1.t - pressed).toBeLessThan(800);
    // И в каждый миг трубка не дальше, чем успела бы за ход в 0,285 с.
    const ahead = Math.max(...up.map((s) => s.hs - Math.max(0, (s.t - pressed) / 285)));
    expect(ahead).toBeLessThanOrEqual(0);
    // Между — только вперёд.
    const mid = up.filter((s) => s.t > pressed && s.t < first1.t).map((s) => s.hs);
    expect([...mid].sort((a, b) => a - b)).toEqual(mid);
    const key = await record(page, 600, () => page.getByTestId('dp-key-5').click());
    const depth = key.map((s) => s.press['5'] ?? 0);
    expect(Math.max(...depth)).toBeGreaterThan(0);
    expect(depth.at(-1)).toBe(0);
    expect(Object.keys(must(key.at(-1), 'запись').press)).toEqual([]);
    const down = await record(page, 900, () => page.getByTestId('dp-handset').click());
    expect(must(down.at(-1), 'запись').hs).toBe(0);
  });

  test('диск в дисковод: огонёк, лоток выезжает, диск ложится, лоток уезжает, привод читает — 5,5 с', async ({
    page,
  }) => {
    await ready(page);
    await page.getByTestId('server-disc').click();
    await expect(page.getByTestId('held')).toBeVisible();
    await page.getByTestId('disc-envelope-open').dispatchEvent('click');
    await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/);
    await page.keyboard.press('Escape');
    await expect(page.getByTestId('held')).toBeHidden();
    const d = must(await page.getByTestId('server-disc-out').boundingBox(), 'диск');
    const drive = must(await page.getByTestId('disc-drive').boundingBox(), 'дисковод');
    const rec = await record(page, 6500, async () => {
      await page.mouse.move(d.x + d.width / 2, d.y + d.height / 2);
      await page.mouse.down();
      await page.mouse.move(drive.x + drive.width / 2, drive.y + drive.height / 2, { steps: 10 });
      await page.mouse.up();
    });
    await expect(page.getByTestId('computer')).toBeVisible({ timeout: 10_000 });
    const t0 = must(
      rec.find((s) => s.drive.led),
      'огонёк не загорелся',
    ).t;
    const at = (ms: number) =>
      must(
        rec.findLast((s) => s.t <= t0 + ms),
        `нет записи на ${ms} мс`,
      ).drive;
    // Сначала горит огонёк, лоток стоит; потом едет; выехал — пустой, диск ложится.
    expect(at(200)).toMatchObject({ out: 0, led: true, disc: false });
    expect(at(1000).out).toBeGreaterThan(0.2);
    expect(at(1000).out).toBeLessThan(0.9);
    expect(at(2150)).toMatchObject({ out: 1, disc: true });
    // Уезжает с диском; закрыт — привод читает.
    expect(at(3100).out).toBeGreaterThan(0.2);
    expect(at(3100).out).toBeLessThan(0.9);
    expect(at(3100).disc).toBe(true);
    expect(at(4200).out).toBe(0);
    const end = must(
      rec.find((s) => s.t > t0 + 1000 && !s.drive.led && s.drive.out === 0 && !s.drive.disc),
      'вставка не кончилась',
    );
    expect(end.t - t0).toBeGreaterThan(5400);
    expect(end.t - t0).toBeLessThan(6400);
  });
});
