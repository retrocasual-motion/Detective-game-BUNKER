import { describe, expect, it } from 'vitest';
import { BAR_COUNT, BAR_MAX, FLAT_BARS, histBars } from './hist.ts';

const px = (...grey: number[]) => grey.flatMap((g) => [g, g, g, 255]);

describe('гистограмма экрана «подробно» (ART-108)', () => {
  it('18 столбиков; самый частый тон — во всю высоту, пустые — по точке', () => {
    const bars = histBars(px(0, 0, 0, 0, 255));
    expect(bars).toHaveLength(BAR_COUNT);
    expect(bars[0]).toBe(BAR_MAX);
    expect(bars[BAR_COUNT - 1]).toBe(Math.round(Math.sqrt(1 / 4) * BAR_MAX));
    expect(bars[5]).toBe(1);
  });

  it('снимка нет — ровный «холм» той же длины', () => {
    expect(histBars([])).toEqual([...FLAT_BARS]);
    expect(FLAT_BARS).toHaveLength(BAR_COUNT);
    expect(Math.max(...FLAT_BARS)).toBeLessThanOrEqual(BAR_MAX);
  });
});
