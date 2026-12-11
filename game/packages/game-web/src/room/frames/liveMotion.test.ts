import { describe, expect, it } from 'vitest';
import { handsetMs, PRESS_MS, pressDepth } from './liveMotion.ts';

describe('ход трубки и кнопок телефона (T-36, времена демо)', () => {
  it('трубка: 260 мс и ещё 2,2 мс на миллиметр подъёма — около 0,3 с на весь ход', () => {
    expect(handsetMs(1, [-0.012, -0.012])).toBeCloseTo(297.3, 0);
    expect(handsetMs(-1)).toBeCloseTo(handsetMs(1));
    // С полпути — короче, но не мгновенно.
    expect(handsetMs(0.5)).toBeCloseTo(278.7, 0);
    expect(handsetMs(0)).toBe(260);
  });

  it('кнопка: вниз за 70 мс, вверх за 130, до и после — отпущена', () => {
    expect(PRESS_MS).toBe(200);
    expect(pressDepth(0)).toBe(0);
    expect(pressDepth(35)).toBeCloseTo(0.5);
    expect(pressDepth(70)).toBeCloseTo(1);
    expect(pressDepth(135)).toBeCloseTo(0.5);
    expect(pressDepth(200)).toBe(0);
    expect(pressDepth(-5)).toBe(0);
    expect(pressDepth(500)).toBe(0);
  });
});
