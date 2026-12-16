import { describe, expect, it } from 'vitest';
import { HAND_CAM_Z, MIN_MM_PER_PX, mmPerPx, propMinZ, propScale } from './frame.ts';

const H = 2 * HAND_CAM_Z * Math.tan((15 * Math.PI) / 180);

describe('кадр вещи-модели в руках (T-37)', () => {
  it('вещь занимает 55 % высоты кадра…', () => {
    // Проигрыватель 110 × 60 мм на 1366 × 768: упирается в высоту.
    const u = propScale([0.11, 0.06], 1366 / 768);
    expect(0.11 * u).toBeCloseTo(0.55 * H, 6);
  });

  it('…или 80 % ширины — что наступит раньше', () => {
    // Широкая вещь в узком кадре: упирается в ширину.
    const u = propScale([0.1, 0.5], 1);
    expect(0.5 * u).toBeCloseTo(0.8 * H, 6);
    expect(0.1 * u).toBeLessThan(0.55 * H);
  });

  it('граница приближения — 0,16 мм вещи на пиксель при любом размере окна', () => {
    for (const [w, h] of [
      [1366, 768],
      [1920, 1080],
    ] as const) {
      const u = propScale([0.11, 0.06], w / h);
      const z = propMinZ(u, h);
      expect(mmPerPx(z, u, h)).toBeCloseTo(MIN_MM_PER_PX, 6);
      expect(z).toBeLessThan(HAND_CAM_Z);
    }
  });

  it('мелкая вещь на большом экране: ближе исходного вида камера не нужна — граница не дальше него', () => {
    // Вещь 20 мм во весь кадр 2160 px: и так 0,017 мм на пиксель.
    const u = propScale([0.02, 0.02], 16 / 9);
    expect(propMinZ(u, 2160)).toBe(HAND_CAM_Z);
  });
});
