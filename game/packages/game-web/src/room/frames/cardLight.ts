import { ROOM_M } from '../camera.ts';

/**
 * Свет на листах доски (T-35; демо — `lite.html`, CARD_DECL и CARD_POST). Карта света доски
 * (`light_on.png`, `light_off.png`) хранит, сколько света уходит от белого листа в каждой точке
 * пробки. Листы игры — разметка страницы, поэтому свет ложится на них умножением: для бумаги листа
 * считается цвет, каким она видна в кадре (та же обработка, что у листов демо: подъём теней, тёплая
 * дымка, кривая плёнки AgX, насыщенность кадра), и делится на цвет бумаги в разметке. Лист на доске
 * выходит того же цвета, что в демо; тёмное на листе темнеет в той же доле.
 *
 * Расчёты отдельно от картинок — проверяются тестами.
 */

export interface Grade {
  lift: readonly [number, number, number];
  haze: readonly [number, number, number];
  sht: readonly [number, number, number];
}

type V3 = [number, number, number];

const mul = (m: readonly number[], [r, g, b]: V3): V3 => [
  (m[0] ?? 0) * r + (m[1] ?? 0) * g + (m[2] ?? 0) * b,
  (m[3] ?? 0) * r + (m[4] ?? 0) * g + (m[5] ?? 0) * b,
  (m[6] ?? 0) * r + (m[7] ?? 0) * g + (m[8] ?? 0) * b,
];

// Матрицы и числа кривой AgX — как в three (`tonemapping_pars_fragment`), по строкам.
export const SRGB_TO_REC2020 = [
  0.6274, 0.3293, 0.0433, 0.0691, 0.9195, 0.0113, 0.0164, 0.088, 0.8956,
];
export const REC2020_TO_SRGB = [
  1.6605, -0.5876, -0.0728, -0.1246, 1.1329, -0.0083, -0.0182, -0.1006, 1.1187,
];
export const AGX_IN = [
  0.856627153315983, 0.0951212405381588, 0.0482516061458583, 0.137318972929847, 0.761241990602591,
  0.101439036467562, 0.11189821299995, 0.0767994186031903, 0.811302368396859,
];
export const AGX_OUT = [
  1.1271005818144368, -0.11060664309660323, -0.016493938717834573, -0.1413297634984383,
  1.157823702216272, -0.016493938717834257, -0.14132976349843826, -0.11060664309660294,
  1.2519364065950405,
];
export const AGX_MIN_EV = -12.47393;
export const AGX_MAX_EV = 4.026069;

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const contrast = (x: number) => {
  const x2 = x * x;
  const x4 = x2 * x2;
  return (
    15.5 * x4 * x2 -
    40.14 * x4 * x +
    31.96 * x4 -
    6.868 * x2 * x +
    0.4298 * x2 +
    0.1191 * x -
    0.00232
  );
};

/** Кривая плёнки AgX: линейный цвет сцены → линейный цвет экрана (0…1). */
export function agx(c: V3): V3 {
  const v = mul(AGX_IN, mul(SRGB_TO_REC2020, c)).map((x) =>
    contrast(clamp01((Math.log2(Math.max(x, 1e-10)) - AGX_MIN_EV) / (AGX_MAX_EV - AGX_MIN_EV))),
  ) as V3;
  const o = mul(AGX_OUT, v).map((x) => Math.max(0, x) ** 2.2) as V3;
  return mul(REC2020_TO_SRGB, o).map(clamp01) as V3;
}

export const toSrgb = (c: number) => (c < 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055);
export const toLinear = (s: number) => (s < 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4);

/**
 * Каким цветом (sRGB, 0…1) в кадре виден лист с бумагой `paper` (линейный цвет) при свете `light`;
 * `haze` — доля тёплой дымки в этом месте кадра (0,02…1,02).
 */
export function cardColor(paper: V3, light: V3, g: Grade, haze: number): V3 {
  let c = paper.map(
    (p, i) => p * (light[i] ?? 0) + (g.lift[i] ?? 0) + (g.haze[i] ?? 0) * haze,
  ) as V3;
  const l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  const q = clamp01(l / 0.45);
  const t = q * q * (3 - 2 * q);
  const warm = [1.04, 1.0, 0.94];
  c = c.map((x, i) => x * ((g.sht[i] ?? 1) * (1 - t) + (warm[i] ?? 1) * t)) as V3;
  const s = agx(c.map((x) => Math.max(0, x)) as V3).map(toSrgb) as V3;
  // Насыщенность кадра (плёнка, `FIN`): 1,14.
  const y = 0.299 * s[0] + 0.587 * s[1] + 0.114 * s[2];
  return s.map((x) => clamp01(y + (x - y) * 1.14)) as V3;
}

/** Картинка карты света: слева цвет, справа показатель яркости; свет = цвет / 255 · 2^(показатель − 128). */
export function decodeLight(px: Uint8ClampedArray, w: number, h: number): Float32Array {
  const out = new Float32Array(w * h * 3);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const a = (y * 2 * w + x) * 4;
      const k = 2 ** ((px[a + 4 * w] ?? 128) - 128) / 255;
      const b = (y * w + x) * 3;
      for (let ch = 0; ch < 3; ch++) out[b + ch] = (px[a + ch] ?? 0) * k;
    }
  return out;
}

/** Поля вокруг пробки, доля её размера: лист свешивается за край пробки — свет там с края. */
export const LIGHT_PAD = 0.125;

/**
 * Две картинки для умножения (RGBA, верх пробки — сверху): `on` — лист при горящей лампе, доля цвета
 * бумаги; `ratio` — во сколько раз лист темнее при погашенной (поверх `on` с долей 1 − лампа). Размер —
 * карта с полями `LIGHT_PAD` с каждой стороны.
 */
export function lightImages(
  on: Float32Array,
  off: Float32Array,
  w: number,
  h: number,
  grade: { on: Grade; off: Grade },
  paperSrgb: V3,
): { width: number; height: number; on: Uint8ClampedArray; ratio: Uint8ClampedArray } {
  const padX = Math.round(w * LIGHT_PAD);
  const padY = Math.round(h * LIGHT_PAD);
  const W = w + 2 * padX;
  const H = h + 2 * padY;
  const paper = paperSrgb.map(toLinear) as V3;
  const a = new Uint8ClampedArray(W * H * 4);
  const r = new Uint8ClampedArray(W * H * 4);
  // Крайняя точка карты захватывает рейку рамы — свет берётся не ближе полутора точек от края.
  const inX = (x: number) => Math.max(2, Math.min(w - 3, x));
  const inY = (y: number) => Math.max(2, Math.min(h - 3, y));
  // Место точки пробки в кадре 16 : 9 у доски (дымка считается по месту в кадре).
  const corkW = 2 * ROOM_M.corkHalfW;
  const corkH = ROOM_M.corkTop - ROOM_M.corkBottom;
  const frameH = 2 * Math.tan(Math.PI / 8) * (ROOM_M.eyeWall[2] - ROOM_M.deskFarZ + ROOM_M.wallGap);
  const frameW = (frameH * 16) / 9;
  for (let Y = 0; Y < H; Y++)
    for (let X = 0; X < W; X++) {
      const x = inX(X - padX);
      // Сверху картинки — верх пробки; в карте верх пробки — последняя строка.
      const y = inY(h - 1 - (Y - padY));
      const i = (y * w + x) * 3;
      const fu = 0.5 + ((x + 0.5) / w - 0.5) * (corkW / frameW);
      const fv = 0.5 + ((y + 0.5) / h - 0.5) * (corkH / frameH);
      const hx = (fu - 0.5) * 1.5;
      const hy = (fv - 0.7) * 1.15;
      const haze = 0.02 + Math.exp(-(hx * hx + hy * hy) * 4);
      const cOn = cardColor(paper, [on[i] ?? 0, on[i + 1] ?? 0, on[i + 2] ?? 0], grade.on, haze);
      const cOff = cardColor(
        paper,
        [off[i] ?? 0, off[i + 1] ?? 0, off[i + 2] ?? 0],
        grade.off,
        haze,
      );
      const o = (Y * W + X) * 4;
      for (let ch = 0; ch < 3; ch++) {
        const von = Math.min(1, (cOn[ch] ?? 0) / (paperSrgb[ch] ?? 1));
        const voff = Math.min(1, (cOff[ch] ?? 0) / (paperSrgb[ch] ?? 1));
        a[o + ch] = Math.round(von * 255);
        r[o + ch] = Math.round(Math.min(1, von > 0 ? voff / von : 1) * 255);
      }
      a[o + 3] = 255;
      r[o + 3] = 255;
    }
  return { width: W, height: H, on: a, ratio: r };
}
