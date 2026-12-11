import { describe, expect, it } from 'vitest';
import { DRIVE_IDLE, DRIVE_MS, DRIVE_T, driveAt, trayEase } from './drive.ts';

describe('дисковод: вставка диска по времени (T-36, времена демо)', () => {
  it('ход лотка — от 0 до 1 без рывков и возвратов', () => {
    expect(trayEase(0)).toBe(0);
    expect(trayEase(1)).toBe(1);
    let prev = 0;
    let top = 0;
    for (let i = 1; i <= 200; i++) {
      const v = trayEase(i / 200);
      expect(v).toBeGreaterThanOrEqual(prev);
      top = Math.max(top, v - prev);
      prev = v;
    }
    // Ровный ход: самый быстрый шаг немногим быстрее среднего (разгон и остановка коротки).
    expect(top).toBeLessThan((1 / 200) * 1.2);
    expect(trayEase(-1)).toBe(0);
    expect(trayEase(2)).toBe(1);
  });

  it('огонёк загорается сразу, лоток трогается через 0,35 с и едет 1,25 с', () => {
    expect(driveAt(0)).toMatchObject({ out: 0, disc: false, led: true });
    expect(driveAt(349).out).toBe(0);
    expect(driveAt(360).out).toBeGreaterThan(0);
    expect(driveAt(360).out).toBeLessThan(0.01);
    expect(driveAt(350 + 625).out).toBeCloseTo(0.5, 1);
    expect(driveAt(1600).out).toBe(1);
    // Огонёк гаснет через 0,2 с после выезда.
    expect(driveAt(1790).led).toBe(true);
    expect(driveAt(1810).led).toBe(false);
  });

  it('диск ложится на выехавший лоток за 0,32 с, пауза, толчок — лоток уезжает с диском', () => {
    expect(driveAt(1599).disc).toBe(false);
    expect(driveAt(1760)).toMatchObject({ out: 1, disc: true });
    expect(driveAt(1760).land).toBeCloseTo(0.5);
    expect(driveAt(1920).land).toBe(1);
    const push = 1600 + DRIVE_T.land + DRIVE_T.pause;
    expect(driveAt(push - 1)).toMatchObject({ out: 1, led: false });
    expect(driveAt(push)).toMatchObject({ out: 1, led: true });
    expect(driveAt(push + 149).out).toBe(1);
    expect(driveAt(push + 150 + 625)).toMatchObject({ disc: true, led: true });
    expect(driveAt(push + 150 + 625).out).toBeCloseTo(0.5, 1);
    expect(driveAt(push + 150 + 1250).out).toBe(0);
  });

  it('привод читает диск 1,9 с: огонёк сначала горит, потом мерцает; в конце — покой', () => {
    const closed = DRIVE_MS - DRIVE_T.read;
    expect(DRIVE_MS).toBe(5540);
    for (const r of [0, 100, 259]) expect(driveAt(closed + r).led, String(r)).toBe(true);
    const lit = Array.from({ length: 164 }, (_, i) => driveAt(closed + 260 + i * 10).led);
    const on = lit.filter(Boolean).length;
    // Мерцает: и горит, и гаснет, горит чаще.
    expect(on).toBeGreaterThan(lit.length * 0.4);
    expect(on).toBeLessThan(lit.length * 0.85);
    expect(driveAt(DRIVE_MS)).toBe(DRIVE_IDLE);
    expect(driveAt(-1)).toBe(DRIVE_IDLE);
  });
});
