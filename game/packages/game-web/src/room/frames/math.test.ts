import { boardCamera } from '@bunker/shared';
import { Quaternion, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { roomFor } from '../camera.ts';
import { BOARD_UNITS, frameCamera, frameInWindow, keyAt, plateFix, ss } from './math.ts';

/** Числа опорных кадров — из `lite.json` демо (кадр 0 — стол, 8 — доска и телефон). */
const DESK = { pos: [0, 1.24, 1.17], quat: [-0.09584575252022401, 0, 0, 0.9953961983671789] };
const WALL = { pos: [0, 1.16153, 0.5235862935575902], quat: [0, 0, 0, 1] };
const PHONE = {
  pos: [0.6233048508282097, 1.110964957873614, 0.2620505559163512],
  quat: [-0.4760851003074985, -0.16517971141501683, -0.0915606091537001, 0.8588802565279132],
};
/** Проекция кадра с запасом (5184×2592): кадр 16 : 9 — в 1,35 раза у́же и в 1,2 раза ниже. */
const FRAME_PROJ = { x: 1.0059223176554564, y: 2.0118446353109127, shift: 0.16666666666666663 };

const pose = (c: ReturnType<typeof frameCamera>) => {
  const p = new Vector3();
  const q = new Quaternion();
  c.world.decompose(p, q, new Vector3());
  return { p: p.toArray(), q: q.toArray() };
};
const near = (a: number[], b: number[], digits = 4) =>
  a.forEach((v, i) => {
    expect(v).toBeCloseTo(b[i] ?? Number.NaN, digits);
  });

describe('камера кадров комнаты (T-34)', () => {
  const room = roomFor({ width: 1920, height: 1080 });

  it('за столом, у доски и у телефона камера игры стоит там же, где сняты опорные кадры демо', () => {
    for (const [spot, key] of [
      ['desk', DESK],
      ['wall', WALL],
      ['phone', PHONE],
    ] as const) {
      const c = pose(frameCamera(room.poses[spot], room));
      near(c.p, key.pos);
      near(c.q, key.quat);
    }
  });

  it('проекция окна 16 : 9 — середина кадра с запасом; точка схода — в середине окна', () => {
    const e = frameCamera(room.poses.desk, room).proj.elements;
    expect(e[0]).toBeCloseTo(FRAME_PROJ.x * 1.35, 4);
    expect(e[5]).toBeCloseTo(FRAME_PROJ.y * 1.2, 4);
    expect(e[9]).toBeCloseTo(0, 6);
    expect(e[11]).toBe(-1);
  });

  it('в окне выше 16 : 9 точка схода ниже середины — как у кадра с запасом вверх', () => {
    // Окно 4 : 3 показывает кадр на всю его высоту (запас вверх): точка схода — как у самого кадра.
    const tall = roomFor({ width: 1024, height: 768 });
    const e = frameCamera(tall.poses.desk, tall).proj.elements;
    expect(e[5]).toBeCloseTo(FRAME_PROJ.y, 4);
    expect(e[9]).toBeCloseTo(FRAME_PROJ.shift, 4);
  });

  it('кадр в окне: середина 16 : 9 — по ширине в центре и низом у нижнего края', () => {
    const [kx, ky, ox, oy] = frameInWindow(room);
    expect(kx).toBeCloseTo(1 / 1.35, 5);
    expect(ky).toBeCloseTo(1 / 1.2, 5);
    expect(ox).toBeCloseTo((1 - 1 / 1.35) / 2, 5);
    expect(oy).toBe(0);
    // Окно 4 : 3: кадр покрывает его по высоте целиком (запас вверх), по ширине — середина.
    const [, ky43, , oy43] = frameInWindow(roomFor({ width: 1024, height: 768 }));
    expect(ky43).toBeCloseTo(1, 5);
    expect(oy43).toBe(0);
  });
});

describe('опорные кадры пути', () => {
  it('между какими кадрами стоит камера', () => {
    expect(keyAt(0, 8)).toEqual({ i: 0, f: 0 });
    expect(keyAt(0.5, 8)).toEqual({ i: 4, f: 0 });
    expect(keyAt(0.3, 8).i).toBe(2);
    expect(keyAt(0.3, 8).f).toBeCloseTo(0.4, 6);
    // Конец пути — последний отрезок целиком, а не кадр за концом.
    expect(keyAt(1, 8)).toEqual({ i: 7, f: 1 });
    expect(keyAt(2, 8)).toEqual({ i: 7, f: 1 });
  });

  it('плавная ступень', () => {
    expect(ss(0.87, 1, 0.5)).toBe(0);
    expect(ss(0.87, 1, 1)).toBe(1);
    expect(ss(0, 1, 0.5)).toBeCloseTo(0.5, 6);
  });
});

describe('плита доски идёт за камерой доски', () => {
  const vp = { width: 1366, height: 768 };
  const room = roomFor(vp);

  it('вид «вся доска» — плита на своём месте', () => {
    const f = plateFix(room, boardCamera(vp));
    expect(f.k).toBeCloseTo(1, 3);
    expect(f.dx).toBeCloseTo(0, 3);
    expect(f.dy).toBeCloseTo(0, 3);
  });

  it('приблизили вдвое и сдвинули — плита приближена и сдвинута так же', () => {
    const b = boardCamera(vp);
    // Вдвое крупнее вокруг середины окна и на 100 px вправо (мир уехал влево на 100 / zoom).
    const cam = {
      zoom: b.zoom * 2,
      x: vp.width / 2 - ((vp.width / 2 - b.x) / b.zoom) * b.zoom * 2 - 100,
      y: vp.height / 2 - ((vp.height / 2 - b.y) / b.zoom) * b.zoom * 2,
    };
    const f = plateFix(room, cam);
    expect(f.k).toBeCloseTo(0.5, 3);
    // Вид «вся доска» округлён до 1e-4 масштаба — отсюда допуск.
    expect(f.dx).toBeCloseTo(100 / cam.zoom / BOARD_UNITS, 3);
    expect(f.dy).toBeCloseTo(0, 3);
  });
});
