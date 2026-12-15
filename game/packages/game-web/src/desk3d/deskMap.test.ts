import { describe, expect, it } from 'vitest';
import {
  CAST_K,
  type DeskMap,
  faceLight,
  glslMat3,
  lampShadow,
  mixGrade,
  sheetShadowShift,
  TILE,
  tileLum,
  tileRgb,
} from './deskMap.ts';

/** Карта 2 × 2 точки на участок: при лампе свет слева вдвое ярче, доля лампы справа — ноль (тень). */
function map(): DeskMap {
  const tile = [2, 2] as const;
  const w = 3 * tile[0];
  const h = 2 * tile[1];
  const on = new Float32Array(w * h * 3);
  const off = new Float32Array(w * h * 3);
  const set = (
    u: Float32Array,
    [tx, ty]: readonly [number, number],
    i: number,
    j: number,
    v: number,
  ) => {
    const a = ((ty * tile[1] + j) * w + tx * tile[0] + i) * 3;
    u[a] = u[a + 1] = u[a + 2] = v;
  };
  for (let j = 0; j < 2; j++) {
    set(on, TILE.up, 0, j, 2);
    set(on, TILE.up, 1, j, 1);
    set(off, TILE.up, 0, j, 0.5);
    set(off, TILE.up, 1, j, 0.5);
    set(on, TILE.lamp, 0, j, 1);
    set(on, TILE.lamp, 1, j, 0);
    set(on, TILE.front, 0, j, 0.25);
  }
  return { bb: [-1, 1, -0.5, 0.5], y: 0.77, tile, on, off };
}

describe('карта света стола', () => {
  it('точка стола берёт свою точку своего участка; за краем стола — крайнюю', () => {
    const m = map();
    expect(tileLum(m, 'on', TILE.up, -0.5, 0)).toBeCloseTo(2);
    expect(tileLum(m, 'on', TILE.up, 0.5, 0)).toBeCloseTo(1);
    expect(tileLum(m, 'off', TILE.up, -0.5, 0)).toBeCloseTo(0.5);
    expect(tileLum(m, 'on', TILE.front, -0.5, 0.2)).toBeCloseTo(0.25);
    expect(tileLum(m, 'on', TILE.up, -5, 3)).toBeCloseTo(2);
  });

  it('полоса тени — от лампы, длиннее у высокой вещи и вдали от лампы', () => {
    const m = map();
    const lamp = [-0.9, 1.07, -0.3] as const;
    const low = lampShadow(m, lamp, -0.5, 0, 0.03);
    const high = lampShadow(m, lamp, -0.5, 0, 0.1);
    expect(low.lx).toBeGreaterThan(0);
    expect(low.lz).toBeGreaterThan(0);
    expect(Math.hypot(high.lx, high.lz)).toBeGreaterThan(Math.hypot(low.lx, low.lz));
    const far = lampShadow(m, lamp, -0.1, 0.3, 0.03);
    expect(Math.hypot(far.lx, far.lz)).toBeGreaterThan(Math.hypot(low.lx, low.lz));
    // Сила — доля света лампы в свете места: (2 − 0,5) / 2.
    expect(low.k).toBeCloseTo(0.75 * CAST_K);
    // Длина — по подобию: высота вещи к высоте лампы над ней.
    const d = Math.hypot(-0.5 + 0.9, 0.3);
    expect(Math.hypot(low.lx, low.lz)).toBeCloseTo((0.03 / (1.07 - 0.77 - 0.03)) * d);
  });

  it('лист полосы не даёт; в тени монитора (света лампы нет) полосы нет', () => {
    const m = map();
    const lamp = [-0.9, 1.07, -0.3] as const;
    expect(lampShadow(m, lamp, -0.5, 0, 0.00015).k).toBe(0);
    expect(lampShadow(m, lamp, 0.5, 0, 0.05).k).toBe(0);
  });

  it('полоса не длиннее 45 см', () => {
    const l = lampShadow(map(), [-0.9, 0.9, -0.3], 0.9, 0.4, 0.12);
    expect(Math.hypot(l.lx, l.lz)).toBeCloseTo(0.45);
  });

  it('тень листа сдвинута от лампы на 1,2 мм', () => {
    const [x, z] = sheetShadowShift([0, 1, 0], 0.3, 0.4);
    expect(Math.hypot(x, z)).toBeCloseTo(0.0012);
    expect(x).toBeGreaterThan(0);
    expect(z).toBeGreaterThan(0);
  });

  it('обработка кадра идёт между погашенной и горящей лампой', () => {
    const on = { lift: [1, 1, 1], haze: [0, 0, 0], sht: [1, 1, 1] } as const;
    const off = { lift: [0, 0, 0], haze: [2, 2, 2], sht: [1, 1, 3] } as const;
    expect(mixGrade(on, off, 1)).toEqual({ lift: [1, 1, 1], haze: [0, 0, 0], sht: [1, 1, 1] });
    expect(mixGrade(on, off, 0)).toEqual({ lift: [0, 0, 0], haze: [2, 2, 2], sht: [1, 1, 3] });
    expect(mixGrade(on, off, 0.25).sht[2]).toBeCloseTo(2.5);
  });

  it('матрица для шейдера записана по столбцам', () => {
    expect(glslMat3([1, 2, 3, 4, 5, 6, 7, 8, 9])).toBe(
      'mat3( vec3( 1, 4, 7 ), vec3( 2, 5, 8 ), vec3( 3, 6, 9 ) )',
    );
  });
});

describe('свет грани вещи', () => {
  const flat = (v: { up: number; right: number; left: number; front: number }): DeskMap => {
    const tile = [1, 1] as const;
    const on = new Float32Array(3 * 2 * 3);
    const put = ([tx, ty]: readonly [number, number], x: number) => {
      const a = (ty * 3 + tx) * 3;
      on[a] = on[a + 1] = on[a + 2] = x;
    };
    put(TILE.up, v.up);
    put(TILE.right, v.right);
    put(TILE.left, v.left);
    put(TILE.front, v.front);
    return { bb: [-1, 1, -0.5, 0.5], y: 0.77, tile, on, off: new Float32Array(on.length) };
  };
  const m = flat({ up: 0.6, right: 0.3, left: 0.1, front: 0.2 });

  it('грань вверх, вбок и к сидящему берёт свой участок карты', () => {
    expect(faceLight(m, 1, [0, 1, 0], 0, 0, 0.1)[0]).toBeCloseTo(0.6);
    expect(faceLight(m, 1, [1, 0, 0], 0, 0, 0.1)[0]).toBeCloseTo(0.3);
    expect(faceLight(m, 1, [-1, 0, 0], 0, 0, 0.1)[0]).toBeCloseTo(0.1);
    expect(faceLight(m, 1, [0, 0, 1], 0, 0, 0.1)[0]).toBeCloseTo(0.2);
    // От сидящего — среднее боковых.
    expect(faceLight(m, 1, [0, 0, -1], 0, 0, 0.1)[0]).toBeCloseTo(0.2);
  });

  it('у самого стола бок вдвое темнее; верхней грани это не касается', () => {
    expect(faceLight(m, 1, [1, 0, 0], 0, 0, 0)[0]).toBeCloseTo(0.15);
    expect(faceLight(m, 1, [0, 1, 0], 0, 0, 0)[0]).toBeCloseTo(0.6);
  });

  it('лампа гаснет — свет идёт к карте погашенной лампы', () => {
    expect(faceLight(m, 0, [0, 1, 0], 0, 0, 0.1)[0]).toBe(0);
    expect(faceLight(m, 0.5, [0, 1, 0], 0, 0, 0.1)[0]).toBeCloseTo(0.3);
    expect(tileRgb(m, 0.5, TILE.up, 0, 0)[1]).toBeCloseTo(0.3);
  });

  it('у лампы яркий свет сжат: растёт, но медленнее', () => {
    const hot = flat({ up: 8, right: 0, left: 0, front: 0 });
    const hotter = flat({ up: 12, right: 0, left: 0, front: 0 });
    const a = faceLight(hot, 1, [0, 1, 0], 0, 0, 0.1)[0];
    const b = faceLight(hotter, 1, [0, 1, 0], 0, 0, 0.1)[0];
    expect(a).toBeLessThan(3);
    expect(b).toBeGreaterThan(a);
    expect(b - a).toBeLessThan(1);
  });
});
