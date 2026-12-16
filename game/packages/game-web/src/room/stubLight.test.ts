import { describe, expect, it } from 'vitest';
import { litColor } from './stubLight.ts';

const grade = { lift: [0, 0, 0], haze: [0, 0, 0], sht: [1, 1, 1] } as const;

describe('свет болванок на столе', () => {
  it('ярче свет — светлее грань; без света — чёрная', () => {
    const rgb = (s: string | null) => (s?.match(/\d+/g) ?? []).map(Number);
    const dark = rgb(litColor('#c8b48c', [0.05, 0.05, 0.05], grade));
    const lit = rgb(litColor('#c8b48c', [0.6, 0.6, 0.6], grade));
    expect(lit[0]).toBeGreaterThan(dark[0] ?? 0);
    expect(rgb(litColor('#c8b48c', [0, 0, 0], grade))).toEqual([0, 0, 0]);
  });

  it('прозрачность цвета остаётся; чужая запись цвета — null', () => {
    expect(litColor('#c8b48c80', [0.3, 0.3, 0.3], grade)).toMatch(/\/ 50%\)$/);
    expect(litColor('rgb(1 2 3)', [0.3, 0.3, 0.3], grade)).toBeNull();
  });
});
