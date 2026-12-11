import { roomUrl } from '@bunker/shared';
import { DataUtils } from 'three';

/**
 * Свет комнаты для вещи в руках (T-37): источники и снимок окружения — те же, что у лёгкой
 * страницы демо (`lite.json`, `env_on.png`, `env_off.png`; `lite.html`, `loadEnv` и `inPose`).
 * Нет файлов (CI, чужая машина) — null: сцена берёт запасное окружение, собранное кодом.
 */

export type Lamp = 'on' | 'off';

/** Источник комнаты: место и цель — в метрах комнаты, сила — в канделах. */
export interface RoomLamp {
  name: string;
  spot: boolean;
  color: [number, number, number];
  intensity: number;
  pos: [number, number, number];
  target: [number, number, number] | null;
  angle: number | null;
  penumbra: number | null;
  decay: number;
  distance: number;
}

export interface RoomLight {
  /** Камера комнаты: вещь в руках стоит перед ней. */
  cam: { pos: [number, number, number]; quat: [number, number, number, number] };
  states: Record<Lamp, { lights: RoomLamp[]; exp: number; envInt: number; env: number }>;
}

let meta: Promise<RoomLight | null> | null = null;

/** Источники и камера комнаты (один раз за страницу). */
export function roomLight(): Promise<RoomLight | null> {
  meta ??= fetch(roomUrl('lite.json'))
    .then(async (r) => {
      if (!r.ok) return null;
      const m = (await r.json()) as Partial<RoomLight>;
      const ok = (s?: RoomLight['states'][Lamp]) => !!s && Array.isArray(s.lights);
      if (!m.cam || !m.states || !ok(m.states.on) || !ok(m.states.off)) return null;
      return m as RoomLight;
    })
    .catch(() => null);
  return meta;
}

const env = new Map<Lamp, Promise<Uint16Array | null>>();

/**
 * Снимок окружения комнаты: картинка без потерь — слева цвет шести граней друг под другом, справа
 * показатель яркости; яркость = цвет / 255 · 2^(показатель − 128). Возвращает шесть граней
 * N × N подряд, по четыре числа половинной точности на точку, уже в порядке и зеркале кубической
 * карты (грани ±X меняются местами, каждая отражается по горизонтали).
 */
export function decodeEnv(px: Uint8ClampedArray, n: number): Uint16Array {
  const w = 2 * n;
  const one = DataUtils.toHalfFloat(1);
  const out = new Uint16Array(6 * n * n * 4);
  const order = [1, 0, 2, 3, 4, 5];
  for (let f = 0; f < 6; f++) {
    const y0 = (order[f] ?? f) * n;
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const a = ((y0 + y) * w + (n - 1 - x)) * 4;
        const k = 2 ** ((px[a + 4 * n] ?? 128) - 128) / 255;
        const b = ((f * n + y) * n + x) * 4;
        for (let ch = 0; ch < 3; ch++)
          out[b + ch] = DataUtils.toHalfFloat(Math.min(65000, (px[a + ch] ?? 0) * k));
        out[b + 3] = one;
      }
  }
  return out;
}

/** Грани окружения комнаты при такой лампе (N — из `lite.json`); нет файла — null. */
export function roomEnv(lamp: Lamp, n: number): Promise<Uint16Array | null> {
  let p = env.get(lamp);
  if (!p) {
    p = new Promise<Uint16Array | null>((done) => {
      const im = new Image();
      im.onload = () => {
        const c = document.createElement('canvas');
        c.width = 2 * n;
        c.height = 6 * n;
        const g = c.getContext('2d', { willReadFrequently: true });
        if (!g || im.width !== 2 * n || im.height !== 6 * n) return done(null);
        g.drawImage(im, 0, 0);
        done(decodeEnv(g.getImageData(0, 0, 2 * n, 6 * n).data, n));
      };
      im.onerror = () => done(null);
      im.src = roomUrl(`env_${lamp}.png`);
    });
    env.set(lamp, p);
  }
  return p;
}
