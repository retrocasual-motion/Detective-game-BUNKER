import { describe, expect, it } from 'vitest';
import { LAMP_LIGHT, lampLightAt, swingStep } from './lamp.ts';

describe('свет лампы: нить накаливания (T-36, времена демо)', () => {
  it('загорается за 110 мс, гаснет за 230 — без скачка в начале и в конце', () => {
    expect(lampLightAt(0, true, 0)).toBe(0);
    expect(lampLightAt(0, true, LAMP_LIGHT.on.ms)).toBe(1);
    expect(lampLightAt(1, false, 0)).toBe(1);
    expect(lampLightAt(1, false, LAMP_LIGHT.off.ms)).toBe(0);
    expect(lampLightAt(1, false, 229)).toBeLessThan(0.001);
    expect(lampLightAt(0, true, 109)).toBeGreaterThan(0.999);
  });

  it('идёт в одну сторону, быстро в начале: за треть времени — больше половины', () => {
    for (const on of [true, false]) {
      const D = on ? LAMP_LIGHT.on.ms : LAMP_LIGHT.off.ms;
      let prev = on ? 0 : 1;
      for (let t = 1; t <= D; t++) {
        const v = lampLightAt(on ? 0 : 1, on, t);
        if (on) expect(v).toBeGreaterThanOrEqual(prev);
        else expect(v).toBeLessThanOrEqual(prev);
        prev = v;
      }
      const third = lampLightAt(on ? 0 : 1, on, D / 3);
      expect(on ? third : 1 - third).toBeGreaterThan(0.5);
    }
  });

  it('щёлкнули посреди смены — свет идёт с того места, где был', () => {
    expect(lampLightAt(0.4, true, 0)).toBeCloseTo(0.4);
    expect(lampLightAt(0.4, false, 0)).toBeCloseTo(0.4);
    expect(lampLightAt(0.4, false, 300)).toBe(0);
  });
});

describe('цепочка лампы: маятник', () => {
  const run = (dt: number, s: number, held = false) => {
    let th = 0.1;
    let w = 0;
    const zeros: number[] = [];
    let peak = 0;
    for (let t = 0; t < s; t += dt) {
      const prev = th;
      ({ th, w } = swingStep(th, w, 0, dt, held));
      if (prev > 0 !== th > 0) zeros.push(t + dt);
      if (t > s - 0.8) peak = Math.max(peak, Math.abs(th));
    }
    return { zeros, peak, th };
  };

  it('качается с периодом около 0,8 с и затухает', () => {
    const { zeros, peak } = run(1 / 60, 3);
    const half = ((zeros[3] ?? 0) - (zeros[0] ?? 0)) / 3;
    expect(half * 2).toBeGreaterThan(0.76);
    expect(half * 2).toBeLessThan(0.86);
    // Через три секунды размах — сотые доли начального.
    expect(peak).toBeLessThan(0.1 * 0.06);
    expect(peak).toBeGreaterThan(0);
  });

  it('в руке не раскачивается: идёт за рукой и встаёт', () => {
    let th = 0;
    let w = 0;
    for (let i = 0; i < 60; i++) ({ th, w } = swingStep(th, w, 0.14, 1 / 60, true));
    expect(th).toBeCloseTo(0.14, 2);
    expect(Math.abs(w)).toBeLessThan(0.05);
  });

  it('редкий кадр (0,1 с) маятник не разносит: шаг делится на мелкие', () => {
    const slow = run(0.1, 3);
    expect(Number.isFinite(slow.th)).toBe(true);
    expect(slow.peak).toBeLessThan(0.02);
  });
});
