import { describe, expect, it } from 'vitest';
import { capLight, HAND_CAP } from './handCap.ts';

describe('свет рук без пересвета', () => {
  it('до порога свет не меняется', () => {
    expect(capLight(0)).toBe(0);
    expect(capLight(0.3)).toBe(0.3);
    expect(capLight(HAND_CAP.from)).toBe(HAND_CAP.from);
  });

  it('выше порога растёт плавно и не выше предела', () => {
    let last = capLight(HAND_CAP.from);
    for (const l of [0.6, 1, 2, 5, 20]) {
      const c = capLight(l);
      expect(c).toBeGreaterThan(last);
      expect(c).toBeLessThanOrEqual(l);
      expect(c).toBeLessThanOrEqual(HAND_CAP.to);
      last = c;
    }
    expect(capLight(400)).toBeCloseTo(HAND_CAP.to, 3);
  });

  it('у порога без излома: наклон тот же', () => {
    const e = 1e-4;
    expect((capLight(HAND_CAP.from + e) - HAND_CAP.from) / e).toBeCloseTo(1, 2);
  });
});
