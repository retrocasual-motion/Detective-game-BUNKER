import { DataUtils } from 'three';
import { describe, expect, it } from 'vitest';
import { decodeEnv } from './roomLight.ts';

/** Картинка окружения 2N × 6N: слева цвет, справа показатель яркости. */
function picture(n: number, at: (face: number, x: number, y: number) => [number, number]) {
  const px = new Uint8ClampedArray(2 * n * 6 * n * 4);
  for (let f = 0; f < 6; f++)
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const [colour, exp] = at(f, x, y);
        const a = ((f * n + y) * 2 * n + x) * 4;
        px.set([colour, colour, colour, 255], a);
        px.set([exp, exp, exp, 255], a + 4 * n);
      }
  return px;
}
const read = (out: Uint16Array, n: number, f: number, x: number, y: number) =>
  DataUtils.fromHalfFloat(out[((f * n + y) * n + x) * 4] ?? 0);

describe('окружение комнаты для вещей в руках (T-37)', () => {
  it('яркость = цвет / 255 · 2^(показатель − 128): выше единицы — сохраняется', () => {
    const n = 2;
    const out = decodeEnv(
      picture(n, () => [255, 131]),
      n,
    );
    expect(read(out, n, 2, 0, 0)).toBeCloseTo(8, 3);
    const dark = decodeEnv(
      picture(n, () => [128, 126]),
      n,
    );
    expect(read(dark, n, 4, 1, 1)).toBeCloseTo(128 / 255 / 4, 3);
    // Четвёртое число — непрозрачность.
    expect(DataUtils.fromHalfFloat(out[3] ?? 0)).toBe(1);
  });

  it('грани ±X меняются местами, каждая грань отражена по горизонтали', () => {
    const n = 2;
    // Цвет: номер грани в картинке × 40 + столбец × 10.
    const out = decodeEnv(
      picture(n, (f, x) => [f * 40 + x * 10, 128]),
      n,
    );
    const v = (f: number, x: number) => Math.round(read(out, n, f, x, 0) * 255);
    expect(v(0, 0)).toBe(1 * 40 + 10);
    expect(v(0, 1)).toBe(1 * 40);
    expect(v(1, 0)).toBe(10);
    expect(v(2, 0)).toBe(2 * 40 + 10);
    expect(v(5, 1)).toBe(5 * 40);
  });
});
