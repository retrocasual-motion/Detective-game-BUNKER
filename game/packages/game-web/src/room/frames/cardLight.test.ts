import { describe, expect, it } from 'vitest';
import {
  agx,
  cardColor,
  decodeLight,
  LIGHT_PAD,
  lightImages,
  toLinear,
  toSrgb,
} from './cardLight.ts';

const GRADE = {
  on: { lift: [0.001, 0.001, 0.0021], haze: [0.011, 0.00792, 0.00462], sht: [1, 0.98, 1.08] },
  off: { lift: [0.00128, 0.00208, 0.0064], haze: [0.011, 0.00792, 0.00462], sht: [1, 1, 1.15] },
} as const;
const PAPER: [number, number, number] = [0xe4 / 255, 0xe1 / 255, 0xd8 / 255];

describe('свет на листах доски (T-35)', () => {
  it('кривая плёнки AgX — те же числа, что у шейдера three', () => {
    // Образцы посчитаны отдельно по формуле шейдера (`tonemapping_pars_fragment`).
    const cases: [[number, number, number], [number, number, number]][] = [
      [
        [0.18, 0.18, 0.18],
        [0.21455, 0.2145, 0.2145],
      ],
      [
        [0.307, 0.208, 0.09],
        [0.31952, 0.23313, 0.13086],
      ],
      [
        [1.0, 0.7, 0.3],
        [0.59822, 0.49588, 0.34406],
      ],
      [
        [0.01, 0.01, 0.02],
        [0.00577, 0.007, 0.01832],
      ],
    ];
    for (const [c, want] of cases)
      agx(c).forEach((v, i) => {
        expect(v).toBeCloseTo(want[i] ?? Number.NaN, 4);
      });
  });

  it('sRGB туда и обратно', () => {
    for (const s of [0, 0.02, 0.2, 0.5, 0.9, 1]) expect(toSrgb(toLinear(s))).toBeCloseTo(s, 6);
  });

  it('лист в свете доски — кремовый, темнее бумаги разметки; больше света — светлее', () => {
    const paper = PAPER.map(toLinear) as [number, number, number];
    // Свет середины пробки при горящей лампе (из `light_on.png`).
    const mid = cardColor(paper, [0.396, 0.269, 0.116], GRADE.on, 0.5);
    const top = cardColor(paper, [1.08, 0.71, 0.28], GRADE.on, 0.5);
    mid.forEach((v, i) => {
      expect(v).toBeLessThan(PAPER[i] ?? 0);
      expect(top[i] ?? 0).toBeGreaterThan(v);
    });
    // Тёплый: красного больше, чем синего.
    expect(mid[0]).toBeGreaterThan(mid[2] + 0.1);
    expect(Math.round(mid[0] * 255)).toBeGreaterThan(140);
    expect(Math.round(mid[0] * 255)).toBeLessThan(175);
  });

  it('карта света: цвет · 2^(показатель − 128) / 255', () => {
    // Картинка 2×1 точки: слева цвет, справа показатель.
    const px = new Uint8ClampedArray([255, 128, 0, 255, 127, 127, 127, 255]);
    const l = decodeLight(px, 1, 1);
    expect(l[0]).toBeCloseTo(0.5, 6);
    expect(l[1]).toBeCloseTo(128 / 255 / 2, 6);
    expect(l[2]).toBe(0);
  });

  it('картинки умножения: с полями; при погашенной лампе лист не светлее, чем при горящей', () => {
    const w = 16;
    const h = 8;
    const on = new Float32Array(w * h * 3).fill(0.4);
    const off = new Float32Array(w * h * 3).fill(0.1);
    const img = lightImages(on, off, w, h, GRADE, PAPER);
    expect(img.width).toBe(w + 2 * Math.round(w * LIGHT_PAD));
    expect(img.height).toBe(h + 2 * Math.round(h * LIGHT_PAD));
    for (let i = 0; i < img.on.length; i += 4) {
      expect(img.on[i + 3]).toBe(255);
      expect(img.on[i] ?? 0).toBeLessThan(255);
      expect(img.on[i] ?? 0).toBeGreaterThan(60);
      expect(img.ratio[i] ?? 0).toBeLessThan(255);
    }
    // Поля — тот же свет, что у края (лист, свесившийся за пробку, не светлее соседей).
    expect(img.on[0]).toBe(
      img.on[(Math.round(h * LIGHT_PAD) * img.width + Math.round(w * LIGHT_PAD)) * 4],
    );
  });
});
