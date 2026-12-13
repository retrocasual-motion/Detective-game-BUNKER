import { mediaUrl } from '@bunker/shared';
import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useState } from 'react';
import * as THREE from 'three';
import { useLamp } from '../../room/lamp.ts';
import { type DiscParts, discBuild } from './disc.js';

/**
 * Диск «Прил. 7 · Сервер VL-31» моделью (T-38; `DESK_ROOM_TASK.md`, раздел 3; модуль `disc.js` — копия
 * из лёгкой страницы демо): белый записываемый CD-R с надписью маркером, записанная сторона —
 * зеркало с переливом, износ картой (царапины, отпечатки, пыль). Один и тот же на столе и в руках.
 * Нет карт (CI, чужая машина) — null: диск рисуется по-старому.
 */
export interface DiscMaps {
  top: THREE.Texture;
  wear: THREE.Texture;
}

let maps: Promise<DiscMaps | null> | null = null;

function load(name: string, srgb: boolean): Promise<THREE.Texture | null> {
  return new Promise((done) => {
    new THREE.TextureLoader().load(
      mediaUrl(name),
      (t) => {
        t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
        t.anisotropy = 16;
        done(t);
      },
      undefined,
      () => done(null),
    );
  });
}

/** Карты диска (один раз за страницу). */
export function discMaps(): Promise<DiscMaps | null> {
  maps ??= Promise.all([load('disc-top', true), load('disc-wear', false)]).then(([top, wear]) =>
    top && wear ? { top, wear } : null,
  );
  return maps;
}

/** Карты диска: undefined — грузятся, null — их нет. `on` — нужны ли сейчас. */
export function useDiscMaps(on = true): DiscMaps | null | undefined {
  const [m, setM] = useState<DiscMaps | null | undefined>(undefined);
  useEffect(() => {
    if (!on) return;
    let live = true;
    void discMaps().then((x) => {
      if (live) setM(x);
    });
    return () => {
      live = false;
    };
  }, [on]);
  return on ? m : undefined;
}

/** Сколько записанная сторона берёт от окружения и доля блика при погашенной лампе — числа демо. */
const TRACK_ENV = 2.5;
const NIGHT_SHINE = 0.3;

/**
 * Построить диск в сцене: лежит надписью вверх, размеры в метрах. Блик и перелив записанной стороны
 * идут за светом комнаты — в темноте гаснут.
 */
export function useDisc(m: DiscMaps | null | undefined): DiscParts | null {
  const invalidate = useThree((s) => s.invalidate);
  const lampOn = useLamp((l) => l.on);
  const disc = useMemo(() => {
    if (!m) return null;
    const d = discBuild(THREE, { top: m.top, wear: m.wear, clear: 'fast' });
    d.trackMat.envMapIntensity = TRACK_ENV;
    return d;
  }, [m]);
  useEffect(
    () => () => {
      if (!disc) return;
      disc.group.traverse((o) => {
        const mesh = o as THREE.Mesh;
        if (!mesh.isMesh) return;
        mesh.geometry.dispose();
        (mesh.material as THREE.Material).dispose();
      });
    },
    [disc],
  );
  useEffect(() => {
    if (!disc) return;
    disc.trackMat.userData.U.uShL.value = lampOn ? 1 : NIGHT_SHINE;
    invalidate();
  }, [disc, lampOn, invalidate]);
  return disc;
}
