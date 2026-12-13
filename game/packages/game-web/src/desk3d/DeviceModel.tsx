import { type PropName, propBase } from '@bunker/shared';
import { useThree } from '@react-three/fiber';
import { useEffect, useState } from 'react';
import * as THREE from 'three';
import { LAPTOP_OPTS, PEN_OPTS } from '../hold/props/opts.ts';
import { type PropGroup, type PropOpts, propMedia } from '../hold/props/useProp.ts';
import { roomShownOnce } from '../room/shown.ts';
import { deskPatch, deskPatchFlat, type ThingLight } from './deskLight.ts';

/**
 * Изъятые устройства на столе — те же модели, что в руках (T-38; `DESK_ROOM_TASK.md`, разделы 5 и 8;
 * демо — `deskDevs` в `lite.html`): модуль вещи с лёгким набором карт (`mapSet: 'low'`, ART-63), свет —
 * с карты стола. Лежат: ноутбук закрыт, телефон — экраном вверх, камера — объективом вверх, ручка — на
 * корпусе и флажке; стойка радиопоста стоит, без питания и со сложенной антенной. На столе экраны не
 * светятся (SD-A): питание и экран включает только осмотр в руках.
 */

type Build = (three: typeof THREE, opts: PropOpts & Record<string, unknown>) => PropGroup;

interface Look {
  thing: PropName;
  load: () => Promise<Build>;
  opts?: Record<string, unknown>;
  /** Поворот модуля лёжа, радианы (порядок YXZ). */
  rot: readonly [number, number, number];
  /** Место вещи — по её оси, а не по середине охвата (ручка: флажок сбоку). */
  axis?: boolean;
  /** Размер на столе, доля настоящего. */
  scale?: number;
}

/** Стойка радиопоста на столе — 55 % настоящего размера (RK-2, автор 11.12): иначе закрывает доску. */
export const RACK_SCALE = 0.55;

const RAD = Math.PI / 180;

export const DESK_MODELS: Record<string, Look> = {
  '47': {
    thing: 'laptop-47',
    load: () => import('../hold/laptop47/laptop47.js').then((m) => m.buildLaptop47 as Build),
    opts: LAPTOP_OPTS,
    rot: [0, 0, 0],
  },
  '48': {
    thing: 'phone-48',
    load: () => import('../hold/phone48/phone48.js').then((m) => m.buildPhone48 as Build),
    rot: [0, 0, 0],
  },
  '24': {
    thing: 'camera-24',
    load: () => import('../hold/camera24/camera24.js').then((m) => m.buildCamera24 as Build),
    rot: [-90 * RAD, 0, 0],
  },
  '49': {
    thing: 'pen-49',
    load: () => import('../hold/pen49/pen49.js').then((m) => m.buildPen49 as Build),
    opts: PEN_OPTS,
    rot: [-100.7 * RAD, 180 * RAD, 0],
    axis: true,
  },
  '50': {
    thing: 'radiopost-50',
    load: () =>
      import('../hold/radiopost50/radiopost50.js').then((m) => m.buildRadiopost50 as Build),
    opts: { power: false, antenna: false },
    rot: [0, 0, 0],
    scale: RACK_SCALE,
  },
};

/** Охват вещи — по точкам сеток (рамки сеток у повёрнутой вещи завышают размер). */
function span(root: THREE.Object3D): THREE.Box3 {
  const b = new THREE.Box3();
  const v = new THREE.Vector3();
  root.updateMatrixWorld(true);
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    const ps = m.isMesh && m.visible ? m.geometry.attributes.position : undefined;
    if (!ps) return;
    for (let i = 0; i < ps.count; i++)
      b.expandByPoint(v.fromBufferAttribute(ps, i).applyMatrix4(m.matrixWorld));
  });
  return b;
}

/** Размеры моделей на столе, м (только dev) — сверить с размерами вещей стола (`world.ts`, SIZE). */
const seen: Record<string, number[]> = {};
if (import.meta.env.DEV)
  (window as unknown as { __deskDevs?: () => typeof seen }).__deskDevs = () => seen;

export function DeviceModel({
  id,
  p,
  light,
  onReady,
}: {
  id: string;
  /** Метр в пикселях. */
  p: number;
  light: ThingLight;
  /** Вещь построена и карты на ней — можно показывать. */
  onReady: () => void;
}) {
  const invalidate = useThree((s) => s.invalidate);
  const gl = useThree((s) => s.gl);
  const [car, setCar] = useState<THREE.Group | null>(null);
  const look = DESK_MODELS[id];
  // biome-ignore lint/correctness/useExhaustiveDependencies: вещь строится один раз
  useEffect(() => {
    if (!look) return;
    let live = true;
    let made: PropGroup | null = null;
    const mark = (set: string | null) => {
      if (set) gl.domElement.dataset[`dev${id}`] = set;
      else delete gl.domElement.dataset[`dev${id}`];
    };
    // Карты вещи — после первого кадра комнаты: вперёд него в очереди загрузки они не встают.
    const loaded = roomShownOnce().then(() => Promise.all([look.load(), propMedia(look.thing)]));
    void loaded.then(([build, ok]) => {
      if (!live) return;
      const dev = build(THREE, {
        pbr: ok,
        pbrBase: propBase(look.thing),
        mapSet: 'low',
        lowPower: false,
        anisotropy: Math.min(16, gl.capabilities.getMaxAnisotropy()),
        onChange: () => {
          if (live) invalidate();
        },
        ...look.opts,
      });
      made = dev;
      dev.rotation.set(look.rot[0], look.rot[1], look.rot[2], 'YXZ');
      const g = new THREE.Group();
      g.add(dev);
      const box = span(g);
      const c = box.getCenter(new THREE.Vector3());
      if (look.axis) c.z = 0;
      dev.position.sub(c);
      if (import.meta.env.DEV)
        seen[id] = box
          .getSize(new THREE.Vector3())
          .multiplyScalar(look.scale ?? 1)
          .toArray()
          .map((q) => +q.toFixed(4));
      // Свет стола — на каждый материал вещи; свечения (ореолы клавиш и лампочек) не трогаются: без
      // питания они прозрачны.
      dev.traverse((o) => {
        const m = o as THREE.Mesh;
        if (!m.isMesh) return;
        for (const mat of [m.material].flat() as THREE.Material[]) {
          if (!mat || mat.blending === THREE.AdditiveBlending) continue;
          if ((mat as THREE.MeshStandardMaterial).isMeshStandardMaterial) deskPatch(mat, light);
          else if ((mat as THREE.MeshBasicMaterial).isMeshBasicMaterial) deskPatchFlat(mat, light);
        }
      });
      void dev.userData.ready
        .catch(() => {})
        .then(() => {
          if (!live) return;
          setCar(g);
          mark(ok ? 'low' : 'code');
          onReady();
          invalidate();
        });
    });
    return () => {
      live = false;
      made?.userData.dispose();
      mark(null);
    };
  }, [id]);
  return car ? <primitive object={car} scale={p * (look?.scale ?? 1)} /> : null;
}
