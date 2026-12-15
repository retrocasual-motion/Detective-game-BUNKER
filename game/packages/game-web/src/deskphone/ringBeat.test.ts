import { describe, expect, it } from 'vitest';
import {
  BELL,
  nextChange,
  RING_FALL_MS,
  RING_RISE_MS,
  ringLevel,
  ringShake,
  ringSounds,
} from './ringBeat.ts';

const PERIOD = BELL.on + BELL.off;

describe('такт входящего звонка (ART-118, T-40)', () => {
  it('свет вспыхивает на звон и гаснет в паузу', () => {
    expect(ringLevel(0)).toBe(0);
    expect(ringLevel(RING_RISE_MS / 2)).toBeCloseTo(0.5);
    expect(ringLevel(RING_RISE_MS)).toBe(1);
    // Держится до конца звона.
    expect(ringLevel(BELL.on - 1)).toBe(1);
    expect(ringLevel(BELL.on + RING_FALL_MS / 2)).toBeCloseTo(0.5);
    expect(ringLevel(BELL.on + RING_FALL_MS)).toBe(0);
    expect(ringLevel(PERIOD - 1)).toBe(0);
  });

  it('следующий звон — через период: тот же ход', () => {
    for (const t of [0, 60, 700, 1600, 3000])
      expect(ringLevel(3 * PERIOD + t)).toBeCloseTo(ringLevel(t));
    expect(ringSounds(PERIOD + 10)).toBe(true);
    expect(ringSounds(PERIOD + BELL.on + 10)).toBe(false);
  });

  it('свет совпадает со звуком: горит, только пока звенит, и гаснет хвостом не дольше угасания', () => {
    for (let t = 0; t < 2 * PERIOD; t += 25) {
      const lit = ringLevel(t) > 0;
      const tail = t % PERIOD >= BELL.on && t % PERIOD < BELL.on + RING_FALL_MS;
      if (lit) expect(ringSounds(t) || tail).toBe(true);
      // Звенит (кроме самого первого мгновения) — свет есть.
      if (ringSounds(t) && t % PERIOD > 0) expect(lit).toBe(true);
    }
  });

  it('до начала звонка и с негодным временем — темно', () => {
    expect(ringLevel(-5)).toBe(0);
    expect(ringLevel(Number.NaN)).toBe(0);
    expect(ringSounds(-5)).toBe(false);
  });

  it('трубка дрожит только во время звона, в паузе неподвижна', () => {
    let moved = 0;
    for (let t = 0; t < BELL.on; t += 7) {
      const v = ringShake(t);
      expect(v).toBeGreaterThanOrEqual(0);
      expect(v).toBeLessThanOrEqual(1);
      if (v > 0.5) moved++;
    }
    expect(moved).toBeGreaterThan(10);
    for (let t = BELL.on; t < PERIOD; t += 50) expect(ringShake(t)).toBe(0);
  });

  it('между сменами света кадры не считаются: ждать до конца звона или до следующего', () => {
    // Нарастание и угасание — по кадрам.
    expect(nextChange(10, false)).toBe(0);
    expect(nextChange(BELL.on + 10, false)).toBe(0);
    // Полка и пауза — одним ожиданием.
    expect(nextChange(RING_RISE_MS + 50, false)).toBe(BELL.on - RING_RISE_MS - 50);
    expect(nextChange(BELL.on + RING_FALL_MS + 100, false)).toBe(BELL.off - RING_FALL_MS - 100);
    // С дрожью трубки весь звон идёт по кадрам, пауза — ожиданием.
    expect(nextChange(RING_RISE_MS + 50, true)).toBe(0);
    expect(nextChange(BELL.on + RING_FALL_MS + 100, true)).toBe(BELL.off - RING_FALL_MS - 100);
  });
});
