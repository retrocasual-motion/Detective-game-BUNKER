import { frameScale, ROOM_FRAME } from '@bunker/shared';
import type { Viewport } from './camera.ts';

/**
 * Кадр комнаты (ART-127, T-34): готовый снимок из лёгкой страницы демо, 5184 × 2592. Середина 16 : 9
 * лежит у нижнего края кадра; в окне кадр стоит низом на нижнем краю окна, по ширине — посередине.
 * Здесь — перевод точек кадра в точки окна и места вещей следователя в кадре (из `live.json` и по
 * самому кадру): по ним щёлкают точнее, чем по коробкам-заслонкам.
 */

/** Точка кадра комнаты → точка окна (вид «Стол»). */
export function frameToScreen(vp: Viewport, fx: number, fy: number): { x: number; y: number } {
  const s = frameScale(vp);
  return {
    x: vp.width / 2 + (fx - ROOM_FRAME.width / 2) * s,
    y: vp.height - (ROOM_FRAME.height - fy) * s,
  };
}

/** Прямоугольник кадра → прямоугольник окна. */
export function frameRectToScreen(
  vp: Viewport,
  [x0, y0, x1, y1]: readonly [number, number, number, number],
) {
  const a = frameToScreen(vp, x0, y0);
  const b = frameToScreen(vp, x1, y1);
  return { left: a.x, top: a.y, width: b.x - a.x, height: b.y - a.y };
}

/** Места вещей следователя в кадре, точки кадра [x0, y0, x1, y1]. */
export const FRAME_SPOTS = {
  /** Цепочка лампы (`live.chain.rect`). */
  chain: [1925, 1316, 2088, 1635],
  /** Абажур лампы и её ножка с основанием — по ним тоже щёлкают (автор 16.12). */
  lampShade: [1592, 1182, 2095, 1350],
  lampFoot: [1716, 1350, 2021, 1821],
  /** Экран и рамка монитора. */
  monitor: [3087, 1026, 4026, 1632],
  /** Блок компьютера с дисководом — под монитором. */
  drive: [3186, 1640, 3888, 1932],
  /** Телефон с трубкой (`live.ring.rect`). */
  phone: [3825, 1743, 4466, 2295],
} as const;
