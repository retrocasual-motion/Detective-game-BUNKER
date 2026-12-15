/**
 * Гистограмма яркости для экрана «подробно» (ART-108): 18 столбиков, высота — в точках экрана
 * камеры (рамка 64 × 38). Считается по самому снимку; сведений о съёмке не несёт.
 */
export const BAR_COUNT = 18;
export const BAR_MAX = 30;

/** Ровный «холм», пока снимка нет (серая заглушка с номером). */
export const FLAT_BARS: readonly number[] = [
  3, 5, 8, 13, 20, 27, 30, 25, 20, 17, 13, 10, 8, 7, 5, 3, 3, 2,
];

/** Столбики по точкам RGBA: яркость (Rec. 601) → 18 корзин → высоты 1…30. */
export function histBars(rgba: ArrayLike<number>): number[] {
  const bins = new Array<number>(BAR_COUNT).fill(0);
  for (let i = 0; i + 2 < rgba.length; i += 4) {
    const y = 0.299 * (rgba[i] ?? 0) + 0.587 * (rgba[i + 1] ?? 0) + 0.114 * (rgba[i + 2] ?? 0);
    const k = Math.min(BAR_COUNT - 1, Math.floor((y / 256) * BAR_COUNT));
    bins[k] = (bins[k] ?? 0) + 1;
  }
  const top = Math.max(...bins);
  if (!top) return [...FLAT_BARS];
  // Корень: одна большая тёмная или светлая область не прижимает остальные столбики к нулю.
  return bins.map((n) => Math.max(1, Math.round(Math.sqrt(n / top) * BAR_MAX)));
}
