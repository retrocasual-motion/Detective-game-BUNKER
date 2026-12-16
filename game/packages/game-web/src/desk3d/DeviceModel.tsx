import { type PropName, propBase } from '@bunker/shared';
import { useThree } from '@react-three/fiber';
import { useEffect, useState } from 'react';
import * as THREE from 'three';
import { warmCameraImages } from '../camera/images.ts';
import { LAPTOP_OPTS, PEN_OPTS } from '../hold/props/opts.ts';
import { roomLight } from '../hold/props/roomLight.ts';
import { type PropGroup, type PropOpts, propMedia } from '../hold/props/useProp.ts';
import { warmLockBg } from '../laptop/lockBg.ts';
import { warmPhoneImages } from '../phone/images.ts';
import { roomShownOnce } from '../room/shown.ts';
import { deskPatch, deskPatchFlat, loadDeskLight, sceneKey, type ThingLight } from './deskLight.ts';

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
    load: () => {
      // Фото экрана входа — заранее, вместе с моделью: в руках экран сразу с фоном.
      warmLockBg();
      return import('../hold/laptop47/laptop47.js').then((m) => m.buildLaptop47 as Build);
    },
    opts: LAPTOP_OPTS,
    rot: [0, 0, 0],
  },
  '48': {
    thing: 'phone-48',
    load: () => {
      // Обои и значки экрана — заранее, вместе с моделью: в руках экран сразу с картинкой.
      warmPhoneImages();
      return import('../hold/phone48/phone48.js').then((m) => m.buildPhone48 as Build);
    },
    rot: [0, 0, 0],
  },
  '24': {
    thing: 'camera-24',
    load: () => {
      // Снимки (пока заглушки) — вместе с моделью: в руках экран сразу с кадром.
      warmCameraImages();
      return import('../hold/camera24/camera24.js').then((m) => m.buildCamera24 as Build);
    },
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

/** Материалы вещи — «в руке» (прозрачный проход, как делает `Paper`) или как лежит. */
function asTop(root: THREE.Object3D, top: boolean): void {
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    for (const mt of [m.material].flat() as THREE.Material[]) {
      if (!mt) continue;
      mt.userData.clear0 ??= mt.transparent;
      const want = top || mt.userData.clear0;
      if (mt.transparent === want) continue;
      mt.transparent = want;
      mt.needsUpdate = true;
    }
  });
}

const nextFrame = () => new Promise<void>((done) => requestAnimationFrame(() => done()));
/** Сколько карт вещи отдать видеокарте за один кадр, мс работы. */
const UPLOAD_MS = 6;

/**
 * Собрать программы материалов вещи и отдать её карты видеокарте, не останавливая игру (T-38): у пяти
 * моделей десятки программ, и в первом кадре с ними видеокарта собирала их 4–6 с — всё это время игра
 * стояла (первый переход к доске после входа ждал 5,6 с вместо 0,7 с). Сборка идёт в фоне
 * (`compileAsync`), оба вида — «лежит» и «в руке»; карты — по нескольку за кадр. Возвращает состав
 * источников сцены, для которого всё собрано.
 */
export async function warmUp(
  gl: THREE.WebGLRenderer,
  scene: THREE.Scene,
  camera: THREE.Camera,
  g: THREE.Object3D,
  live: () => boolean,
): Promise<number> {
  // Свет стола и окружение меняют программы: ждём, пока сцена узнает, есть ли они.
  const [meta] = await Promise.all([roomLight(), loadDeskLight()]);
  for (let k = 0; meta && !scene.environment && k < 240 && live(); k++) await nextFrame();
  let rev = sceneKey(scene);
  for (let k = 0; k < 3 && live(); k++) {
    rev = sceneKey(scene);
    await gl.compileAsync(g, camera, scene);
    asTop(g, true);
    await gl.compileAsync(g, camera, scene);
    asTop(g, false);
    if (rev === sceneKey(scene)) break;
  }
  const maps = new Set<THREE.Texture>();
  g.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    for (const mt of [m.material].flat() as THREE.Material[])
      for (const v of Object.values(mt ?? {})) {
        const t = v as THREE.Texture | null;
        if (t?.isTexture && t.image) maps.add(t);
      }
  });
  let t0 = performance.now();
  for (const t of maps) {
    if (!live()) break;
    gl.initTexture(t);
    if (performance.now() - t0 > UPLOAD_MS) {
      await nextFrame();
      t0 = performance.now();
    }
  }
  return rev;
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
  /** Вещь построена, карты на ней, программы собраны (для такого состава сцены) — можно показывать. */
  onReady: (rev: number) => void;
}) {
  const invalidate = useThree((s) => s.invalidate);
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const camera = useThree((s) => s.camera);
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
        .then(() => (live ? warmUp(gl, scene, camera, g, () => live) : 0))
        .then((rev) => {
          if (!live) return;
          setCar(g);
          mark(ok ? 'low' : 'code');
          onReady(rev);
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
