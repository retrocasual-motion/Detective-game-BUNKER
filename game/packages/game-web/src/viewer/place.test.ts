import { describe, expect, it } from 'vitest';
import { type Geom, placeSheet } from './place.ts';

/** Окно 1280×720 без панелей; лист 660 шириной. */
const win = (h: number, over: Partial<Geom> = {}): Geom => ({
  w: 660,
  h,
  vw: 1280,
  vh: 720,
  padL: 0,
  padR: 0,
  ...over,
});
/** Страница A4 при ширине 660. */
const A4 = Math.round(660 * Math.SQRT2);

/**
 * Строки кнопок и путь — в единицах интерфейса (правка автора 16.12, T-60, выбор US-B: строки
 * кнопок — 0,75 единицы кадра, строка пути — 0,65, но не мельче 0,8 px); ширина чтения листа — как
 * была, в единицах кадра. Числа теста переписаны под это: при 1280 × 720 обе единицы — 0,8.
 */
const UI = 0.8;

describe('место листа RS-C / SH-2 (ART-83)', () => {
  it('длинный лист целиком — между строками кнопок с зазором 8, по центру', () => {
    const p = placeSheet(win(A4), 'whole', 0);
    expect(p.fits).toBe(false);
    expect(p.y).toBeCloseTo(68 * UI, 5);
    expect(p.y + A4 * p.s).toBeCloseTo(720 - 68 * UI, 5);
    expect(p.x + (660 * p.s) / 2).toBeCloseTo(640, 5);
    expect(p.max).toBe(0);
  });

  it('чтение — ширина 660 при 1280, окно от y = 110 до нижней строки; прокрутка — в пределах листа', () => {
    const top = placeSheet(win(A4), 'read', 0);
    expect(top.s).toBe(1);
    expect(top.x).toBeCloseTo(310, 5);
    expect(top.y).toBe(110 * UI);
    expect(top.readH).toBe(720 - 110 * UI - 60 * UI);
    expect(top.max).toBe(A4 - top.readH);
    // Дальше конца лист не едет: низ листа — у нижней строки кнопок.
    const end = placeSheet(win(A4), 'read', 99_999);
    expect(end.scroll).toBe(end.max);
    expect(end.y + A4).toBeCloseTo(720 - 60 * UI, 5);
    // И выше начала — тоже.
    expect(placeSheet(win(A4), 'read', -500).y).toBe(110 * UI);
  });

  it('короткий лист виден целиком при ширине чтения — режимов нет: и «целиком», и «чтение» дают одно место', () => {
    const a = placeSheet(win(400), 'whole', 0);
    const b = placeSheet(win(400), 'read', 120);
    expect(a.fits).toBe(true);
    expect(a.s).toBe(1);
    expect(a).toEqual(b);
    // По центру между строками кнопок.
    expect(a.y + 200).toBeCloseTo(360, 5);
  });

  it('другой экран — те же доли: при 1920×1080 лист в полтора раза крупнее; строки кнопок — 0,75 от этого, строка пути — 0,65', () => {
    const p = placeSheet(win(A4, { vw: 1920, vh: 1080 }), 'read', 0);
    expect(p.u).toBeCloseTo(1.125, 10);
    expect(p.s).toBe(1.5);
    // Окно чтения — под верхней строкой (60 × 1,125) и строкой пути (50 × 0,975).
    expect(p.y).toBeCloseTo(60 * 1.125 + 50 * 0.975, 10);
    expect(p.readH).toBeCloseTo(1080 - p.y - 60 * 1.125, 10);
    const whole = placeSheet(win(A4, { vw: 1920, vh: 1080 }), 'whole', 0);
    expect(whole.y).toBeCloseTo(68 * 1.125, 10);
    // 1366×768: единица — по меньшей стороне; интерфейс — не мельче 0,8 px.
    const small = placeSheet(win(A4, { vw: 1366, vh: 768 }), 'read', 0);
    expect(small.u).toBe(0.8);
    expect(small.s).toBeCloseTo(768 / 720, 5);
  });

  it('открыты панели — лист по центру свободного места; тесно — уже, но не мельче 0,6', () => {
    // Панель заключения слева: 410 занято.
    const withPanel = placeSheet(win(A4, { padL: 410 }), 'read', 0);
    expect(withPanel.x + (660 * withPanel.s) / 2).toBeCloseTo(410 + (1280 - 410) / 2, 5);
    expect(withPanel.s).toBe(1);
    // Панель и блокнот: свободно 500 — лист ужимается под место (поля 12 с каждой стороны).
    const tight = placeSheet(win(A4, { padL: 410, padR: 370 }), 'read', 0);
    expect(tight.s).toBeCloseTo((500 - 24) / 660, 5);
    // Совсем тесно — не мельче 0,6.
    expect(placeSheet(win(A4, { padL: 600, padR: 500 }), 'read', 0).s).toBe(0.6);
  });
});
