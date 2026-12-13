import { deskLight } from '../desk3d/deskLight.ts';
import { faceLight, mixGrade } from '../desk3d/deskMap.ts';
import { ROOM_M, type Room } from './camera.ts';
import { type Shade, shade } from './decor.ts';
import { cardColor, toLinear } from './frames/cardLight.ts';

/**
 * Свет болванок на столе (T-38; `DESK_ROOM_TASK.md`, раздел 8): короба, коробки и конверты, у которых
 * вида ещё нет, рисуются гранями ровного цвета. Чтобы рядом с готовыми вещами они не светились ровным
 * светом, цвет каждой грани берётся с карты света стола — по месту и по тому, куда грань смотрит, — и
 * проходит ту же обработку, что кадр комнаты. Нет карты — прежний ровный свет (`shade`).
 */

/** Доля тёплой дымки посреди стола (по месту в кадре она меняется мало). */
const HAZE = 0.45;

/** Цвет грани `#rrggbb[aa]` при свете `light` — строка для холста; чужая запись цвета — null. */
export function litColor(
  color: string,
  light: readonly [number, number, number],
  grade: Parameters<typeof cardColor>[2],
): string | null {
  const m = /^#([0-9a-f]{6})([0-9a-f]{2})?$/i.exec(color.trim());
  if (!m?.[1]) return null;
  const v = Number.parseInt(m[1], 16);
  const paper = [16, 8, 0].map((s) => toLinear(((v >> s) & 255) / 255)) as [number, number, number];
  const c = cardColor(paper, [light[0], light[1], light[2]], grade, HAZE).map((x) =>
    Math.round(x * 255),
  );
  const alpha = m[2] ? ` / ${Math.round((Number.parseInt(m[2], 16) / 255) * 100)}%` : '';
  return `rgb(${c[0]} ${c[1]} ${c[2]}${alpha})`;
}

/** Чем красить грани болванок при таком свете лампы (0…1); карты нет — undefined (ровный свет). */
export function stubShade(room: Room, lampK: number): Shade | undefined {
  const map = deskLight.map;
  const g = deskLight.grade;
  if (!map || !g) return undefined;
  const grade = mixGrade(g.on, g.off, lampK);
  return (color, k, face) => {
    if (!face) return shade(color, k);
    const x = face.at[0] / room.p;
    const z = face.at[2] / room.p + ROOM_M.deskFarZ;
    const h = Math.max(0, (room.deskY - face.at[1]) / room.p);
    return litColor(color, faceLight(map, lampK, face.n, x, z, h), grade) ?? shade(color, k);
  };
}
