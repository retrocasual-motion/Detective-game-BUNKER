import type { Page, TestInfo } from '@playwright/test';
import { expect, test } from '../e2e/fixtures.ts';
import { shot } from './shot.ts';

/**
 * Этап 4 (VISUAL_RUN): живые части комнаты — цепочка, лоток дисковода, лампа вызова, письма лотка
 * «Входящие», трубка и кнопки телефона. Состояния — для сверки с лёгкой страницей демо (те же, что
 * снимает `scratchpad/s04/demo.mjs`); движение — сериями: настоящий ход записывается по кадрам
 * страницы (числа — в выводе пробы), вид промежуточных состояний снимается их подменой.
 */
type Live = Record<string, unknown>;
const W = (page: Page) =>
  page as unknown as { evaluate<T, A>(f: (a: A) => T, a: A): Promise<T> } & Page;
const live = (page: Page, s: Live | null) =>
  W(page).evaluate(
    (v) => (window as unknown as { __roomLive(f?: unknown): unknown }).__roomLive(v),
    s,
  );
const lampAt = (page: Page, k: number | null) =>
  W(page).evaluate(
    (v) => (window as unknown as { __roomLamp(k: number | null): void }).__roomLamp(v),
    k,
  );
const hold = (page: Page, t: number | null) =>
  W(page).evaluate(
    (v) => (window as unknown as { __roomHold(t: number | null): void }).__roomHold(v),
    t,
  );

const framesOn = async (page: Page) => {
  await expect(page.getByTestId('scene')).not.toHaveAttribute('data-frames', 'wait', {
    timeout: 20_000,
  });
  await page.waitForTimeout(3500);
};
const settled = async (page: Page, view: string) => {
  await expect(page.getByTestId('scene')).toHaveAttribute('data-spot', view, { timeout: 15_000 });
  await expect(page.getByTestId('scene')).toHaveAttribute('data-moving', 'false');
};

const DESK: Record<string, Live> = {
  a: {
    chain: { pull: 1, th: 0.1 },
    drive: { out: 1, disc: false, led: true },
    ring: true,
    inbox: 0,
  },
  b: { drive: { out: 1, disc: true, led: false }, inbox: 6, hs: 1, press: { '5': 1 } },
  c: {
    chain: { pull: 0.15, th: 0 },
    drive: { out: 0.5, disc: false, led: false },
    inbox: 1,
    hs: 0.5,
    press: { reset: 1 },
  },
};
const PHONE: Record<string, Live> = {
  p1: { ring: true },
  p2: { hs: 1, press: { '5': 1 } },
  p3: { hs: 0.5, press: { reset: 0.65 } },
};

async function states(page: Page, info: TestInfo, lamp: 'on' | 'off') {
  for (const [n, s] of Object.entries(DESK)) {
    await live(page, s);
    await page.waitForTimeout(1500);
    await shot(page, info, '4', `desk_${n}_${lamp}`);
  }
  await live(page, null);
  await page.getByTestId('desk-phone').click();
  await settled(page, 'phone');
  for (const [n, s] of Object.entries(PHONE)) {
    await live(page, s);
    await page.waitForTimeout(1500);
    await shot(page, info, '4', `phone_${n}_${lamp}`);
  }
  await live(page, null);
  await page.getByTestId('nav-phone-back').click();
  await settled(page, 'desk');
}

test('живые части: состояния на столе и у телефона, лампа горит и погашена', async ({
  page,
}, info) => {
  await framesOn(page);
  console.log('live:', JSON.stringify(await live(page, undefined as unknown as null)));
  await states(page, info, 'on');
  await page.getByTestId('lamp-chain').click();
  await page.waitForTimeout(1500);
  await states(page, info, 'off');
});

test('цепочка поверх листов доски: отклонённая не пропадает за листом, на месте покоя следа нет', async ({
  page,
}, info) => {
  await framesOn(page);
  const clip = await around(page, 'lamp-chain', [120, 60, 120, 40]);
  for (const [n, th] of [
    ['rest', 0],
    ['left', -0.14],
    ['right', 0.14],
  ] as const) {
    await live(page, th === 0 ? { chain: { pull: 0, th: 0 } } : { chain: { pull: 0.5, th } });
    await page.waitForTimeout(700);
    await shot(page, info, '4', `chain_cards_${n}`, clip);
  }
  await live(page, null);
});

/** Участок окна вокруг вещи (с полями), для вырезок серий. */
async function around(page: Page, testId: string, pad: [number, number, number, number]) {
  const b = await page.getByTestId(testId).boundingBox();
  if (!b) throw new Error(`нет ${testId}`);
  const vp = page.viewportSize() ?? { width: 1366, height: 768 };
  const x = Math.max(0, b.x - pad[0]);
  const y = Math.max(0, b.y - pad[1]);
  return {
    x,
    y,
    width: Math.min(vp.width - x, b.width + pad[0] + pad[2]),
    height: Math.min(vp.height - y, b.height + pad[1] + pad[3]),
  };
}

/** Записать настоящий ход: состояние живых частей и свет лампы на каждом кадре страницы. */
async function record(page: Page, ms: number, act: () => Promise<void>) {
  await page.evaluate((dur) => {
    const w = window as unknown as {
      __roomLive(): Record<string, unknown> | null;
      __rec: unknown[];
    };
    w.__rec = [];
    const t0 = performance.now();
    const tick = (now: number) => {
      const s = w.__roomLive();
      const k = Number(
        getComputedStyle(document.querySelector('.scene') as Element).getPropertyValue(
          '--lamp-k',
        ) || 1,
      );
      w.__rec.push({ t: Math.round(now - t0), k, ...s });
      if (now - t0 < dur) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, ms);
  await act();
  await page.waitForTimeout(ms + 200);
  return page.evaluate(() => (window as unknown as { __rec: Live[] }).__rec);
}

/** Из записи — count кадров равномерно по времени от from до to мс. */
function pick(rec: Live[], from: number, to: number, count: number) {
  return Array.from({ length: count }, (_, i) => {
    const t = from + ((to - from) * i) / (count - 1);
    return rec.reduce((a, b) =>
      Math.abs((b.t as number) - t) < Math.abs((a.t as number) - t) ? b : a,
    );
  });
}

async function replay(
  page: Page,
  info: TestInfo,
  name: string,
  frames: Live[],
  clip: { x: number; y: number; width: number; height: number },
  key: (f: Live) => Live,
) {
  for (const [i, f] of frames.entries()) {
    await live(page, key(f));
    await lampAt(page, f.k as number);
    await page.waitForTimeout(120);
    await shot(page, info, '4', `${name}_${String(i).padStart(2, '0')}`, clip);
  }
  await live(page, null);
  await lampAt(page, null);
}

test('движение: цепочка и свет лампы', async ({ page }, info) => {
  await framesOn(page);
  const chain = page.getByTestId('lamp-chain');
  const clip = await around(page, 'lamp-chain', [260, 200, 260, 60]);
  for (const to of ['off', 'on'] as const) {
    const rec = await record(page, 3200, async () => {
      await chain.hover();
      await page.waitForTimeout(250);
      await chain.click();
    });
    const c = (f: Live) => f.chain as { pull: number; th: number };
    const click = rec.find((f, i) => i > 0 && f.k !== rec[i - 1]?.k)?.t as number;
    const t0 = (rec.find((f) => c(f).pull > 0.001)?.t as number) ?? 0;
    console.log(
      `chain→${to}: hover@${t0} light@${click}`,
      JSON.stringify(
        rec
          .filter((f) => (f.t as number) >= t0 - 20 && (f.t as number) < click + 900)
          .filter((_, i) => i % 2 === 0)
          .map((f) => [
            f.t,
            +c(f).pull.toFixed(3),
            +c(f).th.toFixed(4),
            +(f.k as number).toFixed(3),
          ]),
      ),
    );
    // Ход: от наведения до конца первого качания — 16 кадров; хвост качания — ещё 6.
    const fr = [...pick(rec, t0, click + 420, 16), ...pick(rec, click + 500, click + 2400, 6)];
    await replay(page, info, `chain_${to}`, fr, clip, (f) => ({ chain: f.chain }));
    await page.mouse.move(40, 40);
    await page.waitForTimeout(400);
  }
});

test('движение: трубка и кнопка телефона', async ({ page }, info) => {
  await framesOn(page);
  await page.getByTestId('desk-phone').click();
  await settled(page, 'phone');
  const vp = page.viewportSize() ?? { width: 1366, height: 768 };
  const clip = { x: 0, y: 0, width: vp.width, height: vp.height };
  const up = await record(page, 700, () => page.getByTestId('dp-handset').click());
  console.log(
    'hs up:',
    JSON.stringify(
      up.filter((f) => (f.hs as number) > 0).map((f) => [f.t, +(f.hs as number).toFixed(3)]),
    ),
  );
  const a = (up.find((f) => (f.hs as number) > 0)?.t as number) ?? 0;
  await replay(page, info, 'hs_up', pick(up, a - 20, a + 320, 14), clip, (f) => ({ hs: f.hs }));
  const key = await record(page, 500, () => page.getByTestId('dp-key-5').click());
  const depth = (f: Live) => ((f.press as Record<string, number>)['5'] ?? 0) as number;
  console.log(
    'key:',
    JSON.stringify(key.filter((f) => depth(f) > 0).map((f) => [f.t, +depth(f).toFixed(3)])),
  );
  const b = (key.find((f) => depth(f) > 0)?.t as number) ?? 0;
  await replay(page, info, 'key5', pick(key, b - 20, b + 220, 12), clip, (f) => ({
    hs: 1,
    press: f.press,
  }));
  const soft = await record(page, 500, () => page.getByTestId('dp-reset').click());
  console.log(
    'reset:',
    JSON.stringify(
      soft.map((f) => (f.press as Record<string, number>).reset ?? 0).filter((v) => v > 0).length,
    ),
  );
  const down = await record(page, 700, () => page.getByTestId('dp-handset').click());
  const d0 = (down.find((f) => (f.hs as number) < 1)?.t as number) ?? 0;
  await replay(page, info, 'hs_down', pick(down, d0 - 20, d0 + 320, 14), clip, (f) => ({
    hs: f.hs,
  }));
  // Со стола: та же трубка мелко.
  await page.getByTestId('nav-phone-back').click();
  await settled(page, 'desk');
  const small = await around(page, 'desk-phone', [80, 80, 80, 60]);
  await replay(page, info, 'hs_desk', pick(up, a - 20, a + 320, 14), small, (f) => ({ hs: f.hs }));
});

test('движение: лоток дисковода — вставка диска', async ({ page }, info) => {
  await framesOn(page);
  await page.getByTestId('server-disc').click();
  await expect(page.getByTestId('held')).toBeVisible();
  await page.waitForTimeout(900);
  await page.getByTestId('disc-envelope-open').dispatchEvent('click');
  await expect(page.getByTestId('held')).toHaveAttribute('aria-label', /Диск/);
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('held')).toBeHidden();
  const disc = page.getByTestId('server-disc-out');
  await expect(disc).toBeVisible();
  await shot(page, info, '4', 'disc_on_desk');
  const d = await disc.boundingBox();
  const drive = await page.getByTestId('disc-drive').boundingBox();
  if (!d || !drive) throw new Error('нет диска или дисковода');
  const clip = await around(page, 'disc-drive', [140, 120, 140, 160]);
  const rec = await record(page, 6200, async () => {
    await page.mouse.move(d.x + d.width / 2, d.y + d.height / 2);
    await page.mouse.down();
    await page.mouse.move(drive.x + drive.width / 2, drive.y + drive.height / 2, { steps: 10 });
    await page.mouse.up();
  });
  const dr = (f: Live) => f.drive as { out: number; disc: boolean; led: boolean; land?: number };
  const t0 = (rec.find((f) => dr(f).led)?.t as number) ?? 0;
  console.log(
    `drive: start@${t0}`,
    JSON.stringify(
      rec
        .filter((f) => (f.t as number) >= t0)
        .filter((_, i) => i % 8 === 0)
        .map((f) => [
          (f.t as number) - t0,
          +dr(f).out.toFixed(3),
          dr(f).disc ? 1 : 0,
          dr(f).led ? 1 : 0,
          +(dr(f).land ?? 0).toFixed(2),
        ]),
    ),
  );
  await expect(page.getByTestId('computer')).toBeVisible({ timeout: 10_000 });
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('computer')).toHaveCount(0);
  await page.waitForTimeout(800);
  const fr = [
    ...pick(rec, t0, t0 + 1600, 9),
    ...pick(rec, t0 + 1650, t0 + 2240, 5),
    ...pick(rec, t0 + 2390, t0 + 3640, 8),
    ...pick(rec, t0 + 3700, t0 + 5500, 4),
  ];
  await replay(page, info, 'tray', fr, clip, (f) => ({ drive: f.drive }));
});

test('пути камеры с живыми частями: лоток выдвинут, трубка снята, лампа вызова, шесть писем', async ({
  page,
}, info) => {
  await framesOn(page);
  const busy = { drive: { out: 1, disc: true, led: true }, ring: true, hs: 1, inbox: 6 };
  await live(page, busy);
  await page.waitForTimeout(1500);
  for (const [name, go, back, spot] of [
    ['live_to_wall', 'nav-up', 'nav-down', 'wall'],
    ['live_to_phone', 'desk-phone', 'nav-phone-back', 'phone'],
  ] as const) {
    await hold(page, 0);
    await page.getByTestId(go).click();
    for (let k = 0; k < 13; k++) {
      await hold(page, k / 12);
      await page.waitForTimeout(150);
      await shot(page, info, '4', `${name}_${String(k).padStart(2, '0')}`);
    }
    await hold(page, null);
    await settled(page, spot);
    await page.getByTestId(back).click();
    await settled(page, 'desk');
  }
  await live(page, null);
});

test.describe('уменьшить движение', () => {
  test.use({ reducedMotion: 'reduce' });
  test('цепочка, трубка, кнопка — без хода: сразу на месте', async ({ page }, info) => {
    await framesOn(page);
    const rec = await record(page, 900, async () => {
      await page.getByTestId('lamp-chain').hover();
      await page.getByTestId('lamp-chain').click();
    });
    const c = (f: Live) => f.chain as { pull: number; th: number };
    console.log(
      'reduced chain:',
      JSON.stringify([
        ...new Set(
          rec.map(
            (f) => `${c(f).pull.toFixed(2)}/${c(f).th.toFixed(3)}/${(f.k as number).toFixed(2)}`,
          ),
        ),
      ]),
    );
    await shot(page, info, '4', 'reduced_desk_off');
    await page.getByTestId('desk-phone').click();
    await settled(page, 'phone');
    const hs = await record(page, 600, () => page.getByTestId('dp-handset').click());
    console.log(
      'reduced hs:',
      JSON.stringify([...new Set(hs.map((f) => (f.hs as number).toFixed(2)))]),
    );
    const key = await record(page, 500, () => page.getByTestId('dp-key-5').click());
    console.log(
      'reduced key:',
      JSON.stringify([
        ...new Set(key.map((f) => ((f.press as Record<string, number>)['5'] ?? 0).toFixed(2))),
      ]),
    );
    await shot(page, info, '4', 'reduced_phone_up');
  });
});
