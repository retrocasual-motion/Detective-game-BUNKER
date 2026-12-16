/**
 * Место листа на экране (RS-C, SH-2; ART-83, T-27): чистый расчёт — по нему стоят сам лист, линии
 * обреза, шкала чтения и тесты. Размеры — в единицах кадра 1280×720 (theme/h1.css, --u).
 */

import { frameUnit, uiUnit, viewUnit } from '../theme/unit.ts';

/**
 * Строки кнопок сверху и снизу (единицы комнаты); под верхней — строка пути, 50 единиц вещи в руках:
 * окно чтения начинается под ней (SH-2; при равных единицах — y = 110).
 */
const ROW = 60;
const WHOLE_GAP = 8;
const PATH_ROW = 50;
/** Лист шире свободного места (открыты панели) — ужимается, но не мельче этого. */
const MIN_READ = 0.6;

/** Размеры листа и окна: всё, из чего считается место листа на экране. */
export interface Geom {
  /** Лист в своей раскладке (без масштаба). */
  w: number;
  h: number;
  /** Окно просмотрщика и поля под открытые панели. */
  vw: number;
  vh: number;
  padL: number;
  padR: number;
}

/** Где лист стоит на экране: целиком или в окне чтения (RS-C, SH-2). */
export function placeSheet(g: Geom, mode: 'whole' | 'read', scroll: number) {
  // Строки кнопок — в единицах комнаты, строка пути — в единицах вещи в руках (US-B); ширина чтения
  // листа — в единицах кадра.
  const u = uiUnit(g.vw, g.vh);
  const v = viewUnit(g.vw, g.vh);
  const f = frameUnit(g.vw, g.vh);
  const free = g.vw - g.padL - g.padR;
  const cx = g.padL + free / 2;
  // Ширина чтения — 660 при 1280; тесно — лист уже.
  const sR = Math.max(MIN_READ * f, Math.min(f, (free - 24 * f) / Math.max(1, g.w)));
  const wholeTop = (ROW + WHOLE_GAP) * u;
  const wholeH = g.vh - 2 * wholeTop;
  const readTop = ROW * u + PATH_ROW * v;
  const readH = g.vh - readTop - ROW * u;
  // Короткий лист виден целиком и при ширине чтения — режимов нет.
  const fits = g.h * sR <= wholeH;
  if (fits || mode === 'whole') {
    const s = fits ? sR : Math.min(sR, wholeH / Math.max(1, g.h));
    return {
      s,
      x: cx - (g.w * s) / 2,
      y: wholeTop + (wholeH - g.h * s) / 2,
      fits,
      sR,
      readTop,
      readH,
      max: 0,
      scroll: 0,
      u,
    };
  }
  const max = Math.max(0, g.h * sR - readH);
  const at = Math.max(0, Math.min(max, scroll));
  return {
    s: sR,
    x: cx - (g.w * sR) / 2,
    y: max > 0 ? readTop - at : readTop + (readH - g.h * sR) / 2,
    fits,
    sR,
    readTop,
    readH,
    max,
    scroll: at,
    u,
  };
}
