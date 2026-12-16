/**
 * Живые части комнаты (T-36; лёгкая страница демо, `live.json`): цепочка лампы, лоток дисковода с
 * огоньком, лампа вызова, трубка и кнопки телефона, письма лотка «Входящие». Комната — готовый кадр,
 * поэтому и они — участки кадров: ложатся в составной кадр стола, а на опорные кадры пути к доске и
 * подлёта к телефону — свои участки (выдвинутый лоток и снятая трубка в переходе не пропадают).
 *
 * Здесь — только расчёт: по состоянию частей — какие участки куда положить. Рисует `LiveLayer.ts`.
 */

export type Rect4 = readonly [number, number, number, number];
/** Клетка листа кадров в долях картинки: x, y (от нижнего края), ширина, высота. */
export type Cell = readonly [number, number, number, number];

interface Sheet {
  rect: Rect4;
  cols: number;
  rows: number;
}
type KeySpots = Record<string, Record<string, Rect4>>;

/** `live.json`. */
export interface LiveMeta {
  /** Сколько кадров хода у лотка дисковода. */
  n: number;
  tray: Sheet & { led: Rect4 };
  ring: { rect: Rect4 };
  chain: {
    rect: Rect4;
    rim: number;
    tip: number;
    ax: number;
    kx: number;
    ay: number;
    ky: number;
    len: number;
    travel: number;
  };
  /** Участки на опорных кадрах пути к доске. */
  path?: { size: [number, number]; on: KeySpots; off: KeySpots };
  phone?: {
    n: number;
    lift?: [number, number];
    hs: Sheet;
    keys: { rects: Rect4[] };
    lcd: { ink: { on: [number, number, number]; off: [number, number, number] } };
  };
  inbox?: { n: number; base: number; rect: Rect4 };
  /** Участки на опорных кадрах подлёта к телефону; `phone` — последний кадр, телефон крупно. */
  fly?: {
    on: KeySpots;
    off: KeySpots;
    phone: { n: number; ring: Rect4; hs: Sheet; keys: { rects: Rect4[] } };
  };
}

/** Служебные кнопки телефона в листах кадров: после двенадцати цифровых. */
export const PHONE_KEYS = [
  '1',
  '2',
  '3',
  '4',
  '5',
  '6',
  '7',
  '8',
  '9',
  '*',
  '0',
  '#',
  'erase',
  'reset',
  'redial',
] as const;
export type PhoneKey = (typeof PHONE_KEYS)[number];

/** Что сейчас с живыми частями. */
export interface LiveState {
  /** Цепочка: насколько вытянута (0…1) и отклонена (рад). */
  chain: { pull: number; th: number };
  /**
   * Дисковод: насколько выехал лоток (0…1), лежит ли на нём диск, горит ли огонёк; `land` —
   * насколько диск уже лёг на лоток (0…1; нет — лежит).
   */
  drive: { out: number; disc: boolean; led: boolean; land?: number };
  /** Лампа вызова: сила света, 0…1 (мигает в такт звону, ART-118). */
  ring: number;
  /** Дрожь трубки на рычаге, пока звенит: 0…1 (доля первого кадра подъёма); нет — 0. */
  shake?: number;
  /** Сколько писем в лотке «Входящие» (0…6). */
  inbox: number;
  /** Трубка: 0 — лежит, 1 — снята (между — в движении). */
  hs: number;
  /** Насколько утоплены кнопки телефона (0…1), по именам. */
  press: Partial<Record<PhoneKey, number>>;
}

export const LIVE_IDLE: LiveState = {
  chain: { pull: 0, th: 0 },
  drive: { out: 0, disc: false, led: false },
  ring: 0,
  inbox: -1,
  hs: 0,
  press: {},
};

/** Участок: место в точках кадра, картинка (или две клетки листа с долей второй), сила, растушёвка края. */
export interface Patch {
  r: Rect4;
  a: string;
  ca?: Cell;
  cb?: Cell;
  /** Доля второй клетки. */
  f?: number;
  /** Сила участка, 0…1. */
  k?: number;
  /** Растушёвка края, точек кадра: шва с кадром не видно. */
  fe?: number;
  /** Участок со своей маской: красится только то, что в нём изменилось. */
  al?: boolean;
}
/** Цепочка: рисуется полосой, которая тянется и качается. */
export interface ChainDraw {
  chain: true;
  a: string;
  pull: number;
  th: number;
}
export type Item = Patch | ChainDraw;

type Lamp = 'on' | 'off';
const EPS = 1e-4;

/** Клетка номер j (с единицы) листа кадров: слева направо, сверху вниз. */
export const sheetCell = (j: number, cols: number, rows: number): Cell => [
  ((j - 1) % cols) / cols,
  1 - (Math.floor((j - 1) / cols) + 1) / rows,
  1 / cols,
  1 / rows,
];

/**
 * Ход 0…1 по листу из n кадров: две соседние клетки и доля второй. В начале хода первая клетка
 * проявляется из кадра покоя (сила k).
 */
export function sheetAt(x01: number, n: number, cols: number, rows: number) {
  const x = Math.max(0, Math.min(1, x01)) * n;
  const a = Math.max(1, Math.min(n, Math.floor(x)));
  const b = Math.min(n, a + 1);
  return {
    ca: sheetCell(a, cols, rows),
    cb: sheetCell(b, cols, rows),
    f: x < 1 ? 0 : x - a,
    k: Math.min(1, x),
  };
}

/** Клетка кнопки телефона (лист 4 × 4, номер с единицы). */
const keyCell = (c: number): Cell => sheetCell(c, 4, 4);
/** Вид листа кнопок: трубка снята, горит лампа вызова или покой. */
const keySet = (s: LiveState) => (s.hs > 0.5 ? 'h1' : s.ring > 0.5 ? 'rg' : 'h0');
/**
 * Где трубка по листу кадров из n: снята и идёт — `hs`; лежит и дрожит от звонка — до первого кадра
 * подъёма (около миллиметра: настоящий кадр, а не сдвиг картинки).
 */
const hsAt = (s: LiveState, n: number) => (s.hs > EPS ? s.hs : (s.shake ?? 0) / n);
const inboxOn = (m: LiveMeta, s: LiveState) =>
  !!m.inbox && s.inbox >= 0 && Math.min(m.inbox.n - 1, s.inbox) !== m.inbox.base;
const inboxCell = (m: LiveMeta, s: LiveState): Cell => {
  const n = m.inbox?.n ?? 7;
  return [Math.min(n - 1, Math.max(0, s.inbox)) / n, 0, 1 / n, 1];
};
/** Насколько диск лежит на лотке, 0…1. */
const discOn = (s: LiveState) => (s.drive.disc ? Math.min(1, Math.max(0, s.drive.land ?? 1)) : 0);
const pressed = (s: LiveState) =>
  PHONE_KEYS.flatMap((id, i) => {
    const v = s.press[id] ?? 0;
    return v > 1e-3 ? [{ c: i + 1, v }] : [];
  });

/** Самый большой наклон цепочки, рад (в руке; качается она слабее). */
export const CHAIN_SWING = 0.14;
/** Поля ячейки вокруг участков и шаг сетки, точек кадра (см. `deskCells`). */
const CELL_PAD = 32;
const CELL_GRID = 16;

/**
 * Ячейки кадра стола, где бывают живые части: цепочка лампы; дисковод с телефоном; лоток «Входящие».
 * Пересобирается не весь кадр (13 млн точек), а только ячейка, где что-то сдвинулось. Ячейка шире
 * своих участков на поля и стоит на сетке 16 точек: её уменьшенные копии совпадают с копиями
 * самого кадра, и края ячейки в кадре не видны.
 */
export function deskCells(m: LiveMeta, frame: readonly [number, number]): Rect4[] {
  const C = m.chain;
  const swing = Math.ceil(CHAIN_SWING * C.len * C.ky) + 8;
  const groups: Rect4[][] = [
    [[C.rect[0] - swing, C.rect[1], C.rect[2] + swing, C.rect[3]]],
    [
      m.tray.rect,
      m.tray.led,
      m.ring.rect,
      ...(m.phone ? [m.phone.hs.rect, ...m.phone.keys.rects] : []),
    ],
    ...(m.inbox ? [[m.inbox.rect]] : []),
  ];
  const down = (v: number) => Math.max(0, Math.floor((v - CELL_PAD) / CELL_GRID) * CELL_GRID);
  const up = (v: number, max: number) =>
    Math.min(max, Math.ceil((v + CELL_PAD) / CELL_GRID) * CELL_GRID);
  return groups.map((g) => [
    down(Math.min(...g.map((r) => r[0]))),
    down(Math.min(...g.map((r) => r[1]))),
    up(Math.max(...g.map((r) => r[2])), frame[0]),
    up(Math.max(...g.map((r) => r[3])), frame[1]),
  ]);
}

/** В какой ячейке участок (цепочка — в первой); −1 — ни в какой. */
export function cellOf(cells: readonly Rect4[], it: Item): number {
  if ('chain' in it) return 0;
  const cx = (it.r[0] + it.r[2]) / 2;
  const cy = (it.r[1] + it.r[3]) / 2;
  return cells.findIndex((c) => cx >= c[0] && cx <= c[2] && cy >= c[1] && cy <= c[3]);
}

/** Есть ли что класть в кадр стола (иначе показывается исходный кадр). */
export function deskActive(m: LiveMeta, s: LiveState): boolean {
  return (
    s.chain.pull > EPS ||
    Math.abs(s.chain.th) > EPS ||
    s.drive.out > EPS ||
    s.drive.led ||
    s.ring > EPS ||
    inboxOn(m, s) ||
    (!!m.phone && (hsAt(s, m.phone.n) > EPS || pressed(s).length > 0))
  );
}

/** Участки кадра стола при таком состоянии лампы. */
export function deskItems(m: LiveMeta, s: LiveState, nm: Lamp): Item[] {
  const it: Item[] = [];
  if (s.drive.led) it.push({ r: m.tray.led, a: `led_${nm}`, fe: 6 });
  if (s.drive.out > EPS) {
    const sh = sheetAt(s.drive.out, m.n, m.tray.cols, m.tray.rows);
    const land = discOn(s);
    // Диск ложится на лоток: вид лотка с диском проявляется поверх пустого.
    if (land < 1) it.push({ r: m.tray.rect, a: `tray_${nm}_d0`, ...sh, fe: 14 });
    if (land > 0) it.push({ r: m.tray.rect, a: `tray_${nm}_d1`, ...sh, k: sh.k * land, fe: 14 });
  }
  if (s.ring > EPS) it.push({ r: m.ring.rect, a: `ring_${nm}`, k: s.ring, fe: 12 });
  if (m.inbox && inboxOn(m, s))
    it.push({ r: m.inbox.rect, a: `inbox_${nm}`, ca: inboxCell(m, s), fe: 10 });
  const P = m.phone;
  if (P) {
    const hs = hsAt(s, P.n);
    if (hs > EPS)
      it.push({
        r: P.hs.rect,
        a: `hs_${nm}`,
        ...sheetAt(hs, P.n, P.hs.cols, P.hs.rows),
        fe: 14,
        al: true,
      });
    const ks = keySet(s);
    for (const { c, v } of pressed(s)) {
      const r = P.keys.rects[c - 1];
      if (r) it.push({ r, a: `key_${nm}_${ks}`, ca: keyCell(c), k: v, fe: 4 });
    }
  }
  if (s.chain.pull > EPS || Math.abs(s.chain.th) > EPS) {
    it.push({ r: m.chain.rect, a: `chain_bg_${nm}`, fe: 6 });
    it.push({ chain: true, a: `chain_fg_${nm}`, pull: s.chain.pull, th: s.chain.th });
  }
  return it;
}

/** Участки опорного кадра пути к доске номер k. */
export function pathItems(m: LiveMeta, s: LiveState, nm: Lamp, k: number): Patch[] {
  const P = m.path?.[nm]?.[String(k)];
  if (!P) return [];
  const it: Patch[] = [];
  const tn = `t${s.drive.disc ? 1 : 0}`;
  const pre = (n: string) => `lp_${n}_${nm}_${k}`;
  if (s.drive.out > 0.5 && P[tn]) it.push({ r: P[tn], a: pre(tn), fe: 8 });
  if (s.ring > 0.5 && P.rg) it.push({ r: P.rg, a: pre('rg'), fe: 8 });
  if (s.hs > 0.5 && P.hs) it.push({ r: P.hs, a: pre('hs'), fe: 8, al: true });
  if (inboxOn(m, s) && P.ib) it.push({ r: P.ib, a: pre('ib'), ca: inboxCell(m, s), fe: 6 });
  return it;
}

/** Участки опорного кадра подлёта к телефону номер k; K — последний кадр (телефон крупно, живой). */
export function flyItems(m: LiveMeta, s: LiveState, nm: Lamp, k: number, K: number): Patch[] {
  const F = m.fly;
  if (!F) return [];
  const P = F[nm]?.[String(k)] ?? {};
  const it: Patch[] = [];
  const tn = `t${s.drive.disc ? 1 : 0}`;
  const pre = (n: string) => `lq_${n}_${nm}_${k}`;
  if (s.drive.out > 0.5 && P[tn]) it.push({ r: P[tn], a: pre(tn), fe: 8 });
  if (s.drive.led && P.led) it.push({ r: P.led, a: pre('led'), fe: 6 });
  if (inboxOn(m, s) && P.ib) it.push({ r: P.ib, a: pre('ib'), ca: inboxCell(m, s), fe: 6 });
  if (k < K) {
    if (s.ring > 0.5 && P.rg) it.push({ r: P.rg, a: pre('rg'), fe: 8 });
    if (s.hs > 0.5 && P.hs) it.push({ r: P.hs, a: pre('hs'), fe: 8, al: true });
    return it;
  }
  const H = F.phone;
  if (s.ring > EPS) it.push({ r: H.ring, a: `ph3_rg_${nm}`, k: s.ring, fe: 24 });
  const hs = hsAt(s, H.n);
  if (hs > EPS)
    it.push({
      r: H.hs.rect,
      a: `ph3_hs_${nm}`,
      ...sheetAt(hs, H.n, H.hs.cols, H.hs.rows),
      fe: 28,
      al: true,
    });
  const ks = keySet(s);
  for (const { c, v } of pressed(s)) {
    const r = H.keys.rects[c - 1];
    if (!r) continue;
    // Вблизи плавная смена двух видов кнопки читается как двоение значка — смена короче.
    const q = Math.min(1, Math.max(0, (v - 0.3) / 0.4));
    it.push({ r, a: `ph3_key_${nm}_${ks}`, ca: keyCell(c), k: q * q * (3 - 2 * q), fe: 8 });
  }
  return it;
}

/** Ключ состояния для кадров пути: меняется, только когда меняется набор участков. */
export function routeKey(m: LiveMeta, s: LiveState): string {
  return [
    s.drive.out > 0.5 ? 1 : 0,
    s.drive.disc ? 1 : 0,
    s.drive.led ? 1 : 0,
    s.ring > 0.5 ? 1 : 0,
    s.hs > 0.5 ? 1 : 0,
    inboxOn(m, s) ? s.inbox : '',
  ].join();
}

/** Ключ состояния кадра стола и последнего кадра подлёта: всё, от чего зависит картинка. */
export function fullKey(m: LiveMeta, s: LiveState): string {
  return [
    s.chain.pull.toFixed(4),
    s.chain.th.toFixed(4),
    s.drive.out.toFixed(4),
    discOn(s).toFixed(3),
    s.drive.led ? 1 : 0,
    s.ring.toFixed(3),
    hsAt(s, m.phone?.n ?? 16).toFixed(4),
    pressed(s)
      .map((p) => `${p.c}:${p.v.toFixed(3)}`)
      .join('|'),
    inboxOn(m, s) ? s.inbox : '',
  ].join();
}

/** Имена картинок, нужных этим участкам. */
export const itemTextures = (items: readonly Item[]): string[] => [
  ...new Set(items.map((i) => i.a)),
];

/** Расширение файла картинки: цепочка — PNG (точная маска), остальное — WebP. */
export const liveFile = (name: string) =>
  name.startsWith('chain_fg_') ? `${name}.png` : `${name}.webp`;
