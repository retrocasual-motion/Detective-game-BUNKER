import { describe, expect, it } from 'vitest';
import { SEEN_MM_PER_PX, SHOWN, STICKER_SIZE, stickerSeen } from './sticker.ts';

const box = (left: number, width: number) => [
  { x: left, y: 100 },
  { x: left + width, y: 100 },
  { x: left + width, y: 300 },
  { x: left, y: 300 },
];

describe('наклейка на дне ноутбука (A-283): «рассмотрели» — лицом к камере и крупно', () => {
  it('размер плоскости — наклейка 66,4 × 52,4 мм с полями грязи, на модели 80 % (ART-63, автор 26.11)', () => {
    const [w, h] = STICKER_SIZE;
    expect(SHOWN).toBe(0.8);
    expect(w).toBeCloseTo(0.0531, 4);
    expect(h).toBeCloseTo(0.0419, 4);
  });

  it('лицом и шире трети свободной области — да', () => {
    expect(stickerSeen(box(400, 500), 0.9, 1366)).toBe(true);
  });

  it('мелко (издалека) — нет', () => {
    expect(stickerSeen(box(600, 120), 0.95, 1366)).toBe(false);
  });

  it('крупно, но боком или от камеры — нет', () => {
    expect(stickerSeen(box(300, 700), 0.5, 1366)).toBe(false);
    expect(stickerSeen(box(300, 700), -0.9, 1366)).toBe(false);
  });

  it('свободная область уже (открыта папка запроса) — нужна треть её, а не экрана', () => {
    expect(stickerSeen(box(500, 220), 0.9, 1366)).toBe(false);
    expect(stickerSeen(box(500, 220), 0.9, 600)).toBe(true);
  });

  it('граница приближения (ART-121): треть экрана наклейка не займёт — хватает 0,2 мм на пиксель', () => {
    const need = (STICKER_SIZE[0] * 1000) / SEEN_MM_PER_PX;
    expect(need).toBeGreaterThan(250);
    // У самой границы (0,16 мм на пиксель) наклейка 53 мм — 332 px: меньше трети 1366, но рассмотрена.
    expect(need).toBeLessThan((STICKER_SIZE[0] * 1000) / 0.16);
    expect(stickerSeen(box(500, Math.ceil(need)), 0.9, 1366)).toBe(true);
    expect(stickerSeen(box(500, Math.floor(need) - 2), 0.9, 1366)).toBe(false);
    // Боком — и вплотную нет.
    expect(stickerSeen(box(500, 330), 0.5, 1366)).toBe(false);
  });
});
