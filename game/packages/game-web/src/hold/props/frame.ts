/**
 * Кадр вещи-модели в руках (T-37): модели из `design/props-web` построены в метрах, сцена рук — в
 * своих единицах (камера в 6 единицах от вещи, угол зрения 30°, как в демо). Чистые расчёты — без
 * three, чтобы проверять их отдельно.
 */

/** Расстояние камеры рук до вещи, единиц сцены. */
export const HAND_CAM_Z = 6;
/** Угол зрения камеры рук, градусов (в демо — `IN_FOV`). */
export const HAND_FOV = 30;
const TAN = Math.tan((HAND_FOV * Math.PI) / 360);

/** Вещь-модель: охват в позе «в руках» — по вертикали и по горизонтали кадра, м. */
export interface PropFrame {
  size: readonly [number, number];
  /**
   * Во сколько раз дальше обычного стоит ключевой свет рук (в демо — `ls`): у крупной вещи близкий
   * источник давал бы пятно.
   */
  ls?: number;
}

/**
 * Сколько единиц сцены в метре вещи: вещь занимает 55 % высоты кадра или 80 % ширины — что
 * наступит раньше (в демо — `inD0`).
 */
export function propScale(size: readonly [number, number], aspect: number): number {
  const h = 2 * HAND_CAM_Z * TAN;
  return Math.min((0.55 * h) / size[0], (0.8 * h * aspect) / size[1]);
}

/** Не ближе стольких миллиметров вещи на пиксель экрана (ART-121). */
export const MIN_MM_PER_PX = 0.16;

/**
 * Ближе этого камера к вещи не подходит: на пиксель экрана — не меньше `MIN_MM_PER_PX` вещи
 * (буква 3 мм — около 19 пикселей). `unit` — единиц сцены на метр, `heightPx` — высота кадра.
 */
export function propMinZ(unit: number, heightPx: number): number {
  return Math.min(HAND_CAM_Z, ((MIN_MM_PER_PX / 1000) * unit * heightPx) / (2 * TAN));
}

/** Миллиметров вещи на пиксель, когда камера в `z` единицах от неё. */
export const mmPerPx = (z: number, unit: number, heightPx: number) =>
  ((2 * z * TAN) / heightPx / unit) * 1000;
