import { describe, expect, it } from 'vitest';
import {
  BOARD_SCALE,
  lerpPose,
  roomFor,
  thingsPose,
  toCamera,
  toScreen,
  type Vec3,
  walkLength,
  walkU,
} from './camera.ts';

describe('камера комнаты', () => {
  for (const vp of [
    { width: 1366, height: 768 },
    { width: 1920, height: 1080 },
    { width: 1440, height: 900 },
    { width: 1920, height: 800 },
  ]) {
    const r = roomFor(vp);
    const at = (v: Vec3, pose = r.poses.wall) => toScreen(toCamera(v, pose, r.p), r.p, r.vp);

    it(`${vp.width}×${vp.height}: в позе «Стена» углы плоскости доски — ровно углы экрана`, () => {
      const s = BOARD_SCALE;
      const tl = at([(-vp.width / 2) * s, (-vp.height / 2) * s, r.wallZ]);
      const br = at([(vp.width / 2) * s, (vp.height / 2) * s, r.wallZ]);
      expect(tl.x).toBeCloseTo(0, 3);
      expect(tl.y).toBeCloseTo(0, 3);
      expect(br.x).toBeCloseTo(vp.width, 3);
      expect(br.y).toBeCloseTo(vp.height, 3);
    });

    it(`${vp.width}×${vp.height}: у доски пробка с рамой целиком в окне, по центру`, () => {
      const tl = at([-r.corkHalfW, -r.corkHalfH, r.wallZ]);
      const br = at([r.corkHalfW, r.corkHalfH, r.wallZ]);
      expect(tl.x).toBeGreaterThan(0);
      expect(tl.y).toBeGreaterThan(0);
      expect(vp.width - br.x).toBeCloseTo(tl.x, 3);
      expect(vp.height - br.y).toBeCloseTo(tl.y, 3);
    });

    it(`${vp.width}×${vp.height}: за столом пробка видна целиком вверху, стол — внизу до края окна`, () => {
      const d = r.poses.desk;
      const top = at([0, -r.corkHalfH, r.wallZ], d);
      const bottom = at([0, r.corkHalfH, r.wallZ], d);
      const deskFar = at([0, r.deskY, 0], d);
      const deskNear = at([0, r.deskY, r.deskNear], d);
      expect(top.y).toBeGreaterThan(0);
      expect(top.y).toBeLessThan(vp.height * 0.2);
      expect(bottom.y).toBeLessThan(vp.height * 0.65);
      // Низ пробки виден над дальним краем стола.
      expect(deskFar.y).toBeGreaterThan(bottom.y);
      // Ближний край стола — на нижнем краю окна: ниже стол в кадре не дорисован.
      expect(deskNear.y).toBeCloseTo(vp.height, 0);
      const left = at([-r.corkHalfW, 0, r.wallZ], d);
      expect(left.x).toBeGreaterThan(0);
    });
  }

  it('промежуточная поза: t = 0 и t = 1 — концы пути', () => {
    const r = roomFor({ width: 1366, height: 768 });
    expect(lerpPose(r.poses.desk, r.poses.wall, 0)).toEqual(r.poses.desk);
    expect(lerpPose(r.poses.desk, r.poses.wall, 1)).toEqual(r.poses.wall);
  });

  it('комната — в метрах демо: стол 1,88 × 0,92 м, стена в 0,43 м за ним, глаз у доски в 1,41 м от неё', () => {
    const r = roomFor({ width: 1920, height: 1080 });
    expect((r.deskRight - r.deskLeft) / r.p).toBeCloseTo(1.88, 2);
    expect(r.deskNear / r.p).toBeCloseTo(0.92, 2);
    expect(-r.wallZ / r.p).toBeCloseTo(0.429, 3);
    expect((r.poses.wall.eye[2] - r.wallZ) / r.p).toBeCloseTo(1.4128, 3);
    // Угол зрения 45° по высоте кадра 16 : 9.
    expect((2 * Math.atan(1080 / 2 / r.p) * 180) / Math.PI).toBeCloseTo(45, 3);
  });
});

describe('проход к доске: вещи стола уходят навстречу камере', () => {
  const r = roomFor({ width: 1920, height: 1080 });

  it('за столом камера вещей — сама камера; у доски — ближе к стене на длину прохода', () => {
    expect(thingsPose(r.poses.desk, r)).toEqual(r.poses.desk);
    const end = thingsPose(r.poses.wall, r);
    expect((r.poses.wall.eye[2] - end.eye[2]) / r.p).toBeCloseTo(0.7854, 3);
    const mid = lerpPose(r.poses.desk, r.poses.wall, 0.5);
    expect(walkU(mid, r)).toBeCloseTo(0.5, 6);
    expect((mid.eye[2] - thingsPose(mid, r).eye[2]) / r.p).toBeCloseTo(0.7854 / 2, 3);
  });

  it('к телефону вещи стоят на местах: идёт только камера', () => {
    const mid = lerpPose(r.poses.desk, r.poses.phone, 0.5);
    // Глаз идёт вперёд и вправо — по ходу вперёд это тоже «путь к доске»; сдвига вещей у телефона нет
    // потому, что RoomScene берёт камеру вещей только на пути к доске. Сам ход вперёд — не дальше доски.
    expect(walkU(mid, r)).toBeGreaterThan(0);
    expect(walkU(r.poses.phone, r)).toBeLessThanOrEqual(1);
  });

  it('длина прохода — по форме окна: шире окно — длиннее путь', () => {
    expect(walkLength({ width: 1920, height: 1080 })).toBeCloseTo(0.7854, 4);
    expect(walkLength({ width: 1440, height: 900 })).toBeCloseTo(0.7854, 4);
    expect(walkLength({ width: 2560, height: 1080 })).toBeCloseTo(0.9047, 3);
    expect(walkLength({ width: 3840, height: 1080 })).toBeCloseTo(0.9092, 4);
  });
});

describe('со стола — на доску', () => {
  it('точка доски, видимая со стола, возвращается в ту же точку доски', async () => {
    const { screenToBoard } = await import('./camera.ts');
    for (const vp of [
      { width: 1366, height: 768 },
      { width: 1440, height: 900 },
    ]) {
      const r = roomFor(vp);
      for (const [bx, by] of [
        [300, 200],
        [vp.width / 2, vp.height / 2],
        [1100, 560],
      ] as const) {
        const world: Vec3 = [
          (bx - vp.width / 2) * BOARD_SCALE,
          (by - vp.height / 2) * BOARD_SCALE,
          r.wallZ,
        ];
        const s = toScreen(toCamera(world, r.poses.desk, r.p), r.p, r.vp);
        const back = screenToBoard(s, r.poses.desk, r);
        expect(back?.x).toBeCloseTo(bx, 3);
        expect(back?.y).toBeCloseTo(by, 3);
      }
    }
  });

  it('мимо доски (стол внизу экрана) — null', async () => {
    const { screenToBoard } = await import('./camera.ts');
    const r = roomFor({ width: 1366, height: 768 });
    expect(screenToBoard({ x: 683, y: 740 }, r.poses.desk, r)).toBeNull();
  });
});
