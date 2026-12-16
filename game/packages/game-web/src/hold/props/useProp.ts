import { type PropName, propBase } from '@bunker/shared';
import { useThree } from '@react-three/fiber';
import { useEffect, useState } from 'react';
import * as THREE from 'three';
import { softGl } from '../../desk3d/soft.ts';
import { handCap } from './handCap.ts';

/**
 * Вещь-модель из `design/props-web/<вещь>` в сцене рук (T-37): модуль строит группу three.js в
 * метрах; карты поверхностей — из медиа (`/api/prop/<вещь>/…`). Сначала лёгкий набор (вещь видна
 * сразу), затем чистовой — как в демо при первом подъёме. Нет карт (CI, чужая машина) — модуль
 * рисует себя сам (`pbr: false`), механика та же.
 */

/** Общее у всех модулей вещей. */
export interface PropData {
  ready: Promise<unknown>;
  loadMapSet(set: 'full' | 'low'): Promise<unknown>;
  dispose(): void;
  keys?: string[];
  setKeyPressed?(name: string, down: boolean): boolean;
  pressKey?(name: string, ms?: number): boolean;
  keyFromHit?(hit: THREE.Intersection | undefined): string | null;
  stats: { triangles: number; meshes: number; mapSet: string; texMB: number };
}

export type PropGroup<D extends PropData = PropData> = THREE.Group & { userData: D };

/** Что модуль получает при постройке (общие опции; свои — у каждой вещи). */
export interface PropOpts {
  pbr: boolean;
  pbrBase: string;
  mapSet: 'full' | 'low';
  lowPower: boolean;
  anisotropy: number;
  onChange: () => void;
}

/** По какому файлу лёгкого набора узнаём, что карты вещи на сервере есть. */
const PROBE: Record<PropName, string> = {
  'recorder-462': 'front_a.jpg',
  'pen-49': 'body_a.jpg',
  'radiopost-50': 'rx_a.jpg',
  'laptop-47': 'lid_a.jpg',
  'phone-48': 'front_a.jpg',
  'camera-24': 'front_a.jpg',
};

const seen = new Map<PropName, Promise<boolean>>();

/** Есть ли у сервера карты вещи (один запрос за страницу). */
export function propMedia(thing: PropName): Promise<boolean> {
  let p = seen.get(thing);
  if (!p) {
    p = fetch(`${propBase(thing)}pack_low/${PROBE[thing]}`)
      .then((r) => r.ok)
      .catch(() => false);
    seen.set(thing, p);
  }
  return p;
}

/**
 * Построить вещь: null — пока не узнали, есть ли карты. `opts` читаются один раз, при постройке.
 * `data-prop` на сцене — для проб: какой набор карт сейчас на вещи.
 */
export function useProp<G extends PropGroup>(
  thing: PropName,
  build: (three: typeof THREE, opts: PropOpts & Record<string, unknown>) => G,
  opts?: Record<string, unknown>,
): G | null {
  const invalidate = useThree((s) => s.invalidate);
  const gl = useThree((s) => s.gl);
  const [dev, setDev] = useState<G | null>(null);
  // biome-ignore lint/correctness/useExhaustiveDependencies: вещь строится один раз; opts — постоянные
  useEffect(() => {
    let live = true;
    let made: G | null = null;
    const mark = (set: string) => {
      gl.domElement.dataset.prop = `${thing}:${set}`;
    };
    // Без видеокарты (T-54) вещь собирается облегчённой — так, как сами модели собираются на слабом
    // устройстве: меньше сегментов у скруглений, фактуры кодом вдвое меньше. Форма и места деталей
    // те же; сборка и первый кадр — в полтора раза быстрее.
    const soft = softGl(gl);
    void propMedia(thing).then((ok) => {
      if (!live) return;
      made = build(THREE, {
        pbr: ok,
        pbrBase: propBase(thing),
        mapSet: 'low',
        lowPower: soft,
        ...(soft ? { textureSize: 1024 } : {}),
        anisotropy: Math.min(16, gl.capabilities.getMaxAnisotropy()),
        onChange: () => {
          if (live) invalidate();
        },
        ...opts,
      });
      // Свет рук без пересвета — на каждый материал вещи со светом сцены.
      made.traverse((o) => {
        const m = o as THREE.Mesh;
        if (!m.isMesh) return;
        for (const mat of [m.material].flat() as THREE.Material[])
          if ((mat as THREE.MeshStandardMaterial | undefined)?.isMeshStandardMaterial) handCap(mat);
      });
      setDev(made);
      const ud = made.userData;
      void ud.ready
        .then(() => {
          if (!live) return;
          mark(ok ? 'low' : 'code');
          invalidate();
          if (ok) return ud.loadMapSet('full');
        })
        .then((full) => {
          if (!live || !ok || !full) return;
          mark('full');
          invalidate();
        })
        .catch(() => {});
    });
    return () => {
      live = false;
      made?.userData.dispose();
      delete gl.domElement.dataset.prop;
    };
  }, [thing]);
  return dev;
}
