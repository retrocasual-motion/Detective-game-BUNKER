import type { Grade } from '../room/frames/cardLight.ts';

/**
 * Карта света стола (T-38; демо — `lite.html`, `deskInit`, `deskCpu`, `deskPlace`): расчёты отдельно
 * от картинок и шейдера — проверяются тестами.
 *
 * Карта — шесть участков 3 × 2 (`desk.json`: `tile`, `grid`), у каждого — столешница сверху:
 * (0, 0) — свет, уходящий от белой матовой грани, что смотрит вверх; (1, 0) и (2, 0) — вправо и
 * влево; (0, 1) — к сидящему; (1, 1), зелёный — доля света лампы, доходящая сюда; (2, 1) —
 * «свободно». Первая строка участка — ближний к сидящему край стола.
 */
export interface DeskMap {
  /** Границы столешницы в метрах комнаты демо: x от и до, z от и до. */
  bb: readonly [number, number, number, number];
  /** Высота столешницы, м. */
  y: number;
  /** Размер участка, точек. */
  tile: readonly [number, number];
  /** Свет при горящей и погашенной лампе: по три числа на точку, участки 3 × 2. */
  on: Float32Array;
  off: Float32Array;
}

export const TILE = {
  up: [0, 0],
  right: [1, 0],
  left: [2, 0],
  front: [0, 1],
  lamp: [1, 1],
  free: [2, 1],
} as const;

/** Яркость карты в точке стола (x, z — метры демо): участок (tx, ty). */
export function tileLum(
  m: DeskMap,
  which: 'on' | 'off',
  [tx, ty]: readonly [number, number],
  x: number,
  z: number,
): number {
  const [tw, th] = m.tile;
  const b = m.bb;
  const i = Math.max(0, Math.min(tw - 1, Math.floor(((x - b[0]) / (b[1] - b[0])) * tw)));
  const j = Math.max(0, Math.min(th - 1, Math.floor(((b[3] - z) / (b[3] - b[2])) * th)));
  const a = ((ty * th + j) * 3 * tw + tx * tw + i) * 3;
  const u = m[which];
  return 0.2126 * (u[a] ?? 0) + 0.7152 * (u[a + 1] ?? 0) + 0.0722 * (u[a + 2] ?? 0);
}

/** Цвет карты в точке стола: участок (tx, ty), лампа на доле k (0 — погашена, 1 — горит). */
export function tileRgb(
  m: DeskMap,
  k: number,
  [tx, ty]: readonly [number, number],
  x: number,
  z: number,
): [number, number, number] {
  const [tw, th] = m.tile;
  const b = m.bb;
  const i = Math.max(0, Math.min(tw - 1, Math.floor(((x - b[0]) / (b[1] - b[0])) * tw)));
  const j = Math.max(0, Math.min(th - 1, Math.floor(((b[3] - z) / (b[3] - b[2])) * th)));
  const a = ((ty * th + j) * 3 * tw + tx * tw + i) * 3;
  const at = (c: number) => (m.off[a + c] ?? 0) + ((m.on[a + c] ?? 0) - (m.off[a + c] ?? 0)) * k;
  return [at(0), at(1), at(2)];
}

/** Сжатие яркого света у лампы (как в шейдере, `uDS`): с какого света начинается и насколько круто. */
const SOFT = [0.8, 0.5] as const;

/**
 * Свет, уходящий от белой матовой грани вещи (то же, что считает шейдер, `deskLight.ts`): `n` —
 * куда смотрит грань (y вверх, z к сидящему), (x, z) — место на столе, `h` — высота над столешницей, м.
 */
export function faceLight(
  m: DeskMap,
  k: number,
  n: readonly [number, number, number],
  x: number,
  z: number,
  h: number,
): [number, number, number] {
  const w = [n[0] * n[0], n[1] * n[1], n[2] * n[2]] as const;
  const up = tileRgb(m, k, TILE.up, x, z);
  const xp = tileRgb(m, k, TILE.right, x, z);
  const xn = tileRgb(m, k, TILE.left, x, z);
  const front = tileRgb(m, k, TILE.front, x, z);
  const wUp = n[1] > 0 ? w[1] : 0;
  const t = Math.max(0, Math.min(1, h / 0.035));
  const ao = 0.5 + 0.5 * t * t * (3 - 2 * t);
  const occ = ao + (1 - ao) * wUp;
  const e = [0, 1, 2].map((c) => {
    const side = n[0] > 0 ? (xp[c] ?? 0) : (xn[c] ?? 0);
    const zf = n[2] > 0 ? (front[c] ?? 0) : 0.5 * ((xp[c] ?? 0) + (xn[c] ?? 0));
    return (w[0] * side + wUp * (up[c] ?? 0) + (w[1] - wUp) * 0.2 * (up[c] ?? 0) + w[2] * zf) * occ;
  }) as [number, number, number];
  const l = Math.max(e[0], e[1], e[2]);
  if (l > SOFT[0]) {
    const q = (SOFT[0] + SOFT[1] * Math.log(1 + (l - SOFT[0]) / SOFT[1])) / l;
    return [e[0] * q, e[1] * q, e[2] * q];
  }
  return e;
}

/** Самая длинная полоса тени от лампы, м. */
const CAST_MAX = 0.45;
/** Сила полосы тени от лампы (демо, `dshk`). */
export const CAST_K = 0.62;
/** Общая плотность теней вещей на столе (демо, `dsha`; выбор автора 11.12). */
export const SHADOW_K = 0.6;
/** Тоньше этого вещь полосы тени не даёт, м. */
const CAST_MIN_H = 0.004;

/**
 * Полоса тени вещи от лампы: сдвиг (м) — по высоте лампы и вещи, сила — по доле света лампы в этом
 * месте (лампа погашена или вещь в тени монитора — полосы нет). Длину не правим: по геометрии лампы,
 * как у запечённых теней комнаты (решение автора 11.12).
 */
export function lampShadow(
  m: DeskMap,
  lamp: readonly [number, number, number],
  x: number,
  z: number,
  h: number,
): { lx: number; lz: number; k: number } {
  if (h <= CAST_MIN_H) return { lx: 0, lz: 0, k: 0 };
  const dx = x - lamp[0];
  const dz = z - lamp[2];
  const d = Math.hypot(dx, dz);
  const hl = lamp[1] - m.y;
  const len = Math.min(CAST_MAX, (h / Math.max(0.03, hl - h)) * d);
  const on = tileLum(m, 'on', TILE.up, x, z);
  const off = tileLum(m, 'off', TILE.up, x, z);
  const k =
    Math.max(0, Math.min(1, 1 - off / Math.max(on, 1e-5))) * tileLum(m, 'on', TILE.lamp, x, z);
  return d > 1e-3
    ? { lx: (dx / d) * len, lz: (dz / d) * len, k: k * CAST_K }
    : { lx: 0, lz: 0, k: k * CAST_K };
}

/** Сдвиг тени листа от лампы, м (демо, `pshd`): в стопке видно, какой лист сверху. */
export const SHEET_SHADOW_SHIFT = 0.0012;

/** Куда сдвинута тень листа при горящей лампе, м. */
export function sheetShadowShift(
  lamp: readonly [number, number, number],
  x: number,
  z: number,
): [number, number] {
  const dx = x - lamp[0];
  const dz = z - lamp[2];
  const d = Math.hypot(dx, dz) || 1;
  return [(dx / d) * SHEET_SHADOW_SHIFT, (dz / d) * SHEET_SHADOW_SHIFT];
}

/** Обработка кадра между погашенной (k = 0) и горящей (k = 1) лампой. */
export function mixGrade(on: Grade, off: Grade, k: number): Grade {
  const mix = (a: readonly number[], b: readonly number[]) =>
    [0, 1, 2].map((i) => (b[i] ?? 0) + ((a[i] ?? 0) - (b[i] ?? 0)) * k) as [number, number, number];
  return { lift: mix(on.lift, off.lift), haze: mix(on.haze, off.haze), sht: mix(on.sht, off.sht) };
}

/**
 * Матрица 3 × 3 по строкам → запись для шейдера (там — по столбцам).
 */
export function glslMat3(m: readonly number[]): string {
  const col = (c: number) =>
    `vec3( ${[0, 1, 2].map((r) => String(m[r * 3 + c] ?? 0)).join(', ')} )`;
  return `mat3( ${col(0)}, ${col(1)}, ${col(2)} )`;
}
