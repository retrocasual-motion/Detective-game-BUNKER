import { describe, expect, it } from 'vitest';
import { originShift, perspectiveFor, roomFor, toCamera, toScreen } from './camera.ts';

/**
 * Кадр комнаты под окно любой формы (ART-127, T-34; прежде RS-B — камера отъезжала назад): кадр снят
 * с запасом, его середина 16 : 9 видна целиком и стоит у нижнего края окна; камера — одна и та же.
 */
describe('кадр комнаты в окне любой формы', () => {
  const nearY = (vp: { width: number; height: number }) => {
    const r = roomFor(vp);
    return toScreen(toCamera([0, r.deskY, r.deskNear], r.poses.desk, r.p), r.p, r.vp).y;
  };

  it('камера стола — одна и та же в метрах, что бы ни было с окном', () => {
    const ref = roomFor({ width: 1600, height: 900 });
    for (const vp of [
      { width: 1920, height: 1080 },
      { width: 1920, height: 800 },
      { width: 2560, height: 1080 },
      { width: 1440, height: 900 },
      { width: 1366, height: 600 },
    ]) {
      const r = roomFor(vp);
      for (const i of [0, 1, 2])
        expect((r.poses.desk.eye[i] ?? 0) / r.p).toBeCloseTo(
          (ref.poses.desk.eye[i] ?? 0) / ref.p,
          6,
        );
      expect(r.poses.desk.rx).toBe(ref.poses.desk.rx);
    }
  });

  it('ближний край стола — на нижнем краю окна: 16 : 9, шире и выше', () => {
    for (const vp of [
      { width: 1600, height: 900 },
      { width: 1920, height: 800 },
      { width: 2560, height: 1080 },
      { width: 1440, height: 900 },
      { width: 1500, height: 1000 },
    ])
      expect(nearY(vp)).toBeCloseTo(vp.height, 0);
  });

  it('16 : 9 и шире — точка схода посередине окна; выше — ниже середины на половину лишней высоты', () => {
    expect(originShift({ width: 1920, height: 1080 })).toBeCloseTo(0, 6);
    expect(originShift({ width: 2560, height: 1080 })).toBeCloseTo(0, 6);
    // 16 : 10: середина 16 : 9 занимает 810 из 900 px по высоте.
    expect(originShift({ width: 1440, height: 900 })).toBeCloseTo(45, 6);
    // Перспектива — по высоте середины кадра (угол 45°), а не по высоте окна.
    expect(perspectiveFor({ width: 1440, height: 900 })).toBeCloseTo(
      perspectiveFor({ width: 1440, height: 810 }),
      6,
    );
  });

  it('окно выше 3 : 2: запаса кадра вверх не хватает — кадр растёт и закрывает окно', () => {
    // 4 : 3: кадр с запасом (2592 по высоте) — во всю высоту окна.
    const vp = { width: 1280, height: 960 };
    expect(perspectiveFor(vp)).toBeCloseTo((2160 * 960) / 2592 / 2 / Math.tan(Math.PI / 8), 6);
    expect(nearY(vp)).toBeCloseTo(vp.height, 0);
  });
});
