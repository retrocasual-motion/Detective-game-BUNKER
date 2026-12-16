import { describe, expect, it } from 'vitest';
import {
  cellOf,
  deskActive,
  deskCells,
  deskItems,
  flyItems,
  fullKey,
  type Item,
  itemTextures,
  LIVE_IDLE,
  type LiveMeta,
  type LiveState,
  liveFile,
  type Patch,
  pathItems,
  type Rect4,
  routeKey,
  sheetAt,
  sheetCell,
} from './live.ts';

/** Числа — как в `live.json` демо (сокращённо). */
const META: LiveMeta = {
  n: 20,
  tray: { rect: [3503, 1716, 3949, 2072], cols: 17, rows: 2, led: [3717, 1758, 3897, 1985] },
  ring: { rect: [3825, 1743, 4466, 2295] },
  chain: {
    rect: [1925, 1316, 2088, 1635],
    rim: 1324,
    tip: 1613,
    ax: 1994.5,
    kx: 71.5,
    ay: 1289.6,
    ky: 1632.5,
    len: 0.184,
    travel: 0.013,
  },
  path: {
    size: [2592, 1296],
    on: {
      '1': {
        t0: [1740, 900, 1956, 1065],
        t1: [1740, 900, 1956, 1065],
        rg: [1955, 896, 2185, 1166],
        hs: [1869, 881, 2280, 1296],
        ib: [482, 887, 899, 1003],
      },
      '5': { rg: [2379, 1101, 2475, 1196] },
    },
    off: {},
  },
  phone: {
    n: 16,
    lift: [-0.012, -0.012],
    hs: { rect: [3758, 1702, 4167, 2215], cols: 16, rows: 1 },
    keys: {
      rects: Array.from({ length: 15 }, (_, i) => [4100 + i, 1900, 4200 + i, 1980] as const),
    },
    lcd: { ink: { on: [15.2, 20.4, 22.1], off: [14, 24.2, 34.3] } },
  },
  inbox: { n: 7, base: 3, rect: [908, 1741, 1731, 1959] },
  fly: {
    on: {
      '1': {
        t0: [1588, 733, 1772, 878],
        t1: [1588, 733, 1772, 878],
        led: [1675, 756, 1760, 837],
        rg: [1740, 728, 2005, 916],
        hs: [1690, 710, 1872, 945],
        ib: [388, 736, 774, 849],
      },
      '8': { t0: [451, 415, 1475, 1316], led: [950, 347, 1462, 974] },
    },
    off: {},
    phone: {
      n: 16,
      ring: [1109, 297, 2489, 1944],
      hs: { rect: [1082, 325, 1856, 1944], cols: 10, rows: 2 },
      keys: {
        rects: Array.from({ length: 15 }, (_, i) => [1850 + i, 820, 2040 + i, 1010] as const),
      },
    },
  },
};

const at = (s: Partial<LiveState>): LiveState => ({ ...LIVE_IDLE, inbox: 3, ...s });
const names = (it: readonly Item[]) => it.map((i) => i.a);
const patch = (it: readonly Item[], a: string) => it.find((i) => i.a === a) as Patch | undefined;

describe('листы кадров живых частей (T-36)', () => {
  it('клетки листа идут слева направо, сверху вниз; ось y картинки — от нижнего края', () => {
    expect(sheetCell(1, 17, 2)).toEqual([0, 0.5, 1 / 17, 0.5]);
    expect(sheetCell(17, 17, 2)).toEqual([16 / 17, 0.5, 1 / 17, 0.5]);
    expect(sheetCell(18, 17, 2)).toEqual([0, 0, 1 / 17, 0.5]);
    expect(sheetCell(1, 16, 1)).toEqual([0, 0, 1 / 16, 1]);
  });

  it('в начале хода первый кадр проявляется из покоя, дальше — соседние кадры с долей второго', () => {
    const a = sheetAt(0.02, 20, 17, 2);
    expect(a.k).toBeCloseTo(0.4);
    expect(a.f).toBe(0);
    expect(a.ca).toEqual(sheetCell(1, 17, 2));
    const mid = sheetAt(0.525, 20, 17, 2);
    expect(mid.k).toBe(1);
    expect(mid.ca).toEqual(sheetCell(10, 17, 2));
    expect(mid.cb).toEqual(sheetCell(11, 17, 2));
    expect(mid.f).toBeCloseTo(0.5);
    const end = sheetAt(1, 20, 17, 2);
    expect(end.ca).toEqual(sheetCell(20, 17, 2));
    expect(end.cb).toEqual(sheetCell(20, 17, 2));
    // За пределами хода — те же края.
    expect(sheetAt(2, 20, 17, 2)).toEqual(end);
    expect(sheetAt(-1, 20, 17, 2).k).toBe(0);
  });
});

describe('участки кадра стола', () => {
  it('в покое с тремя письмами класть нечего — показывается исходный кадр', () => {
    expect(deskActive(META, at({}))).toBe(false);
    expect(deskItems(META, at({}), 'on')).toEqual([]);
    // Число писем ещё неизвестно — лоток «Входящие» как в кадре.
    expect(deskActive(META, at({ inbox: -1 }))).toBe(false);
  });

  it('цепочка: участок фона под ней и сама цепочка — последней, поверх всего', () => {
    const it = deskItems(META, at({ chain: { pull: 0.15, th: 0 }, ring: 1 }), 'off');
    expect(names(it)).toEqual(['ring_off', 'chain_bg_off', 'chain_fg_off']);
    expect(it.at(-1)).toMatchObject({ chain: true, pull: 0.15, th: 0 });
    // Только качается (не вытянута) — тоже рисуется.
    expect(deskActive(META, at({ chain: { pull: 0, th: 0.01 } }))).toBe(true);
  });

  it('лампа вызова мигает: участок кладётся с её силой; погасла — участка нет (ART-118, T-40)', () => {
    expect(patch(deskItems(META, at({ ring: 1 }), 'on'), 'ring_on')?.k).toBe(1);
    expect(patch(deskItems(META, at({ ring: 0.4 }), 'on'), 'ring_on')?.k).toBe(0.4);
    expect(deskActive(META, at({ ring: 0.4 }))).toBe(true);
    expect(deskActive(META, at({ ring: 0 }))).toBe(false);
    // Кадр пересобирается на каждом шаге вспышки.
    expect(fullKey(META, at({ ring: 0.4 }))).not.toBe(fullKey(META, at({ ring: 0.45 })));
    // Кнопка, нажатая при слабой лампе, — из обычного листа; при яркой — из листа «лампа горит».
    const dim = deskItems(META, at({ ring: 0.4, press: { '5': 1 } }), 'on');
    const lit = deskItems(META, at({ ring: 0.9, press: { '5': 1 } }), 'on');
    expect(names(dim)).toContain('key_on_h0');
    expect(names(lit)).toContain('key_on_rg');
  });

  it('трубка дрожит от звонка: первый кадр её подъёма с силой дрожи, сама она не снята', () => {
    const P = META.phone;
    if (!P) throw new Error('в описании нет телефона');
    const hs = patch(deskItems(META, at({ ring: 1, shake: 0.5 }), 'on'), 'hs_on');
    expect(hs).toMatchObject({ ca: sheetCell(1, P.hs.cols, P.hs.rows), k: 0.5, al: true });
    expect(hs?.f).toBe(0);
    // В паузе звона трубка лежит: участка нет.
    expect(patch(deskItems(META, at({ ring: 0, shake: 0 }), 'on'), 'hs_on')).toBeUndefined();
    // Трубку сняли — идёт своим ходом, дрожь не мешает.
    const up = patch(deskItems(META, at({ hs: 0.5, shake: 1 }), 'on'), 'hs_on');
    expect(up).toMatchObject(sheetAt(0.5, P.n, P.hs.cols, P.hs.rows));
    // Клавиши при дрожи — как при лежащей трубке.
    expect(names(deskItems(META, at({ shake: 1, press: { '1': 1 } }), 'on'))).toContain(
      'key_on_h0',
    );
    expect(fullKey(META, at({ shake: 0.2 }))).not.toBe(fullKey(META, at({ shake: 0.6 })));
  });

  it('лоток: лист пустого лотка или лотка с диском; диск ложится — второй проявляется поверх', () => {
    const empty = deskItems(META, at({ drive: { out: 0.5, disc: false, led: true } }), 'on');
    expect(names(empty)).toEqual(['led_on', 'tray_on_d0']);
    const lying = deskItems(META, at({ drive: { out: 1, disc: true, led: false } }), 'on');
    expect(names(lying)).toEqual(['tray_on_d1']);
    const landing = deskItems(
      META,
      at({ drive: { out: 1, disc: true, led: false, land: 0.25 } }),
      'on',
    );
    expect(names(landing)).toEqual(['tray_on_d0', 'tray_on_d1']);
    expect(patch(landing, 'tray_on_d1')?.k).toBeCloseTo(0.25);
    expect(patch(landing, 'tray_on_d0')?.k).toBe(1);
  });

  it('письма: клетка по числу писем; три письма — как в исходном кадре, участок не нужен', () => {
    for (const n of [0, 1, 2, 4, 5, 6]) {
      const p = patch(deskItems(META, at({ inbox: n }), 'on'), 'inbox_on');
      expect(p?.ca, String(n)).toEqual([n / 7, 0, 1 / 7, 1]);
    }
    expect(deskItems(META, at({ inbox: 3 }), 'on')).toEqual([]);
    // Больше шести в лист не помещается — последний кадр.
    expect(patch(deskItems(META, at({ inbox: 9 }), 'on'), 'inbox_on')?.ca?.[0]).toBeCloseTo(6 / 7);
  });

  it('телефон: трубка — по листу с маской; кнопка — из листа под вид (трубка снята, звонят, покой)', () => {
    const up = deskItems(META, at({ hs: 1, press: { '5': 0.5 } }), 'on');
    expect(names(up)).toEqual(['hs_on', 'key_on_h1']);
    expect(patch(up, 'hs_on')).toMatchObject({ al: true, ca: sheetCell(16, 16, 1) });
    expect(patch(up, 'key_on_h1')).toMatchObject({ ca: sheetCell(5, 4, 4), k: 0.5 });
    expect(names(deskItems(META, at({ ring: 1, press: { reset: 1 } }), 'on'))).toEqual([
      'ring_on',
      'key_on_rg',
    ]);
    const soft = deskItems(META, at({ press: { erase: 1, reset: 1, redial: 1 } }), 'off');
    expect(soft.map((i) => (i as Patch).ca)).toEqual([13, 14, 15].map((c) => sheetCell(c, 4, 4)));
    expect(names(soft)).toEqual(['key_off_h0', 'key_off_h0', 'key_off_h0']);
  });
});

describe('участки опорных кадров', () => {
  const busy = at({
    drive: { out: 1, disc: true, led: true },
    ring: 1,
    hs: 1,
    inbox: 5,
    chain: { pull: 1, th: 0.1 },
  });

  it('путь к доске: лоток, лампа вызова, трубка, письма — где они в этом кадре есть', () => {
    expect(names(pathItems(META, busy, 'on', 1))).toEqual([
      'lp_t1_on_1',
      'lp_rg_on_1',
      'lp_hs_on_1',
      'lp_ib_on_1',
    ]);
    expect(names(pathItems(META, busy, 'on', 5))).toEqual(['lp_rg_on_5']);
    expect(pathItems(META, busy, 'on', 7)).toEqual([]);
    expect(pathItems(META, busy, 'off', 1)).toEqual([]);
    // Лоток посреди хода в путь не идёт: участок — только выдвинутого.
    expect(pathItems(META, at({ drive: { out: 0.4, disc: false, led: false } }), 'on', 1)).toEqual(
      [],
    );
  });

  it('подлёт к телефону: в пути — готовые участки, в последнем кадре телефон живой', () => {
    expect(names(flyItems(META, busy, 'on', 1, 8))).toEqual([
      'lq_t1_on_1',
      'lq_led_on_1',
      'lq_ib_on_1',
      'lq_rg_on_1',
      'lq_hs_on_1',
    ]);
    const end = flyItems(META, at({ ...busy, hs: 0.5, press: { '1': 0.65 } }), 'on', 8, 8);
    expect(names(end)).toEqual(['lq_led_on_8', 'ph3_rg_on', 'ph3_hs_on', 'ph3_key_on_rg']);
    expect(patch(end, 'ph3_hs_on')).toMatchObject({ ca: sheetCell(8, 10, 2), al: true });
    // Вблизи смена вида кнопки короче: на 65 % хода она уже почти вся.
    expect(patch(end, 'ph3_key_on_rg')?.k).toBeGreaterThan(0.95);
    expect(patch(flyItems(META, at({ press: { '1': 0.3 } }), 'on', 8, 8), 'ph3_key_on_h0')?.k).toBe(
      0,
    );
  });

  it('ключ пути меняется только с набором участков, ключ стола — с любым движением', () => {
    const a = at({ drive: { out: 0.7, disc: false, led: false } });
    const b = at({ drive: { out: 0.9, disc: false, led: false } });
    expect(routeKey(META, a)).toBe(routeKey(META, b));
    expect(fullKey(META, a)).not.toBe(fullKey(META, b));
    expect(routeKey(META, a)).not.toBe(routeKey(META, at({})));
    const l0 = at({ drive: { out: 1, disc: true, led: false, land: 0.2 } });
    const l1 = at({ drive: { out: 1, disc: true, led: false, land: 0.6 } });
    expect(fullKey(META, l0)).not.toBe(fullKey(META, l1));
    expect(fullKey(META, at({ chain: { pull: 0, th: 0.01 } }))).not.toBe(fullKey(META, at({})));
  });

  it('файлы: цепочка — PNG с точной маской, остальное — WebP; имена не повторяются', () => {
    expect(liveFile('chain_fg_on')).toBe('chain_fg_on.png');
    expect(liveFile('chain_bg_on')).toBe('chain_bg_on.webp');
    expect(liveFile('lq_hs_off_3')).toBe('lq_hs_off_3.webp');
    expect(itemTextures(deskItems(META, at({ press: { '1': 1, '2': 1 }, hs: 1 }), 'on'))).toEqual([
      'hs_on',
      'key_on_h1',
    ]);
  });
});

describe('ячейки кадра стола (T-36)', () => {
  const FRAME = [5184, 2592] as const;
  const cells = deskCells(META, FRAME);

  it('три ячейки: цепочка, дисковод с телефоном, лоток — по сетке 16 точек, в кадре', () => {
    expect(cells).toHaveLength(3);
    for (const c of cells) {
      for (const v of c) expect(v % 16).toBe(0);
      expect(c[0]).toBeGreaterThanOrEqual(0);
      expect(c[1]).toBeGreaterThanOrEqual(0);
      expect(c[2]).toBeLessThanOrEqual(FRAME[0]);
      expect(c[3]).toBeLessThanOrEqual(FRAME[1]);
    }
  });

  it('ячейки не пересекаются — участок попадает ровно в одну', () => {
    for (let i = 0; i < cells.length; i++)
      for (let j = i + 1; j < cells.length; j++) {
        const [a, b] = [cells[i] as Rect4, cells[j] as Rect4];
        const apart = a[2] <= b[0] || b[2] <= a[0] || a[3] <= b[1] || b[3] <= a[1];
        expect(apart).toBe(true);
      }
  });

  it('цепочка с полным отклонением и полем растушёвки — внутри своей ячейки', () => {
    const C = META.chain;
    const swing = 0.14 * C.len * C.ky;
    const c = cells[0] as Rect4;
    expect(c[0]).toBeLessThanOrEqual(C.rect[0] - swing - 24);
    expect(c[2]).toBeGreaterThanOrEqual(C.rect[2] + swing + 24);
    expect(c[3]).toBeGreaterThanOrEqual(C.rect[3] + 24);
  });

  it('каждый участок любого состояния — в своей ячейке, с запасом на растушёвку', () => {
    const s: LiveState = {
      ...LIVE_IDLE,
      chain: { pull: 1, th: 0.14 },
      drive: { out: 1, disc: true, led: true },
      ring: 1,
      inbox: 6,
      hs: 1,
      press: { '5': 1, reset: 1 },
    };
    const items = deskItems(META, s, 'on');
    expect(items.length).toBeGreaterThan(4);
    for (const it of items) {
      const n = cellOf(cells, it);
      expect(n).toBeGreaterThanOrEqual(0);
      if ('chain' in it) continue;
      const c = cells[n] as Rect4;
      expect(it.r[0] - c[0]).toBeGreaterThanOrEqual(24);
      expect(it.r[1] - c[1]).toBeGreaterThanOrEqual(24);
      expect(c[2] - it.r[2]).toBeGreaterThanOrEqual(24);
      expect(c[3] - it.r[3]).toBeGreaterThanOrEqual(24);
    }
  });
});
