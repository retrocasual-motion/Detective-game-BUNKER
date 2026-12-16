import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import {
  AgXToneMapping,
  AmbientLight,
  BackSide,
  CanvasTexture,
  Color,
  CubeTexture,
  DataTexture,
  DirectionalLight,
  DoubleSide,
  Group,
  HalfFloatType,
  LinearFilter,
  LinearSRGBColorSpace,
  Mesh,
  MeshBasicMaterial,
  NoColorSpace,
  PlaneGeometry,
  PMREMGenerator,
  PointLight,
  Quaternion,
  RGBAFormat,
  Scene,
  SphereGeometry,
  SpotLight,
  type Texture,
  Vector3,
  type WebGLRenderer,
} from 'three';
import { softGl } from '../../desk3d/soft.ts';
import { useLamp } from '../../room/lamp.ts';
import { HAND_CAM_Z, type PropFrame, propScale } from './frame.ts';
import { type Lamp, type RoomLight, roomEnv, roomLight } from './roomLight.ts';

/**
 * Свет рук для вещи-модели (T-37; образец — лёгкая страница демо, `inPose` в `lite.html`): тёплый
 * близкий ключ сверху справа, слабый контровой, немного заполнения — и комната вокруг: её
 * источники (окно, экран монитора, лампа) и снимок окружения, в котором отражаются металл, лак и
 * стекло. Лампа погашена — ключ холодный и слабее, окружение ночное. Тон — как в кадрах комнаты
 * (AgX). Числа — из демо; расстояния там в метрах, поэтому сила точечных источников умножается на
 * квадрат масштаба сцены.
 */

const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

/** Ключ рук в демо: место относительно вещи, м (при `ls` = 1), и сила, кд. */
const KEY_AT = [0.11, 0.17, 0.15] as const;
const KEY_CD = 0.19;
/** Доля силы при погашенной лампе: ключ — 0,4; контровой и заполнение — 0,5. */
const KEY_NIGHT = 0.4;
const RIM = 0.9;
const AMB = 0.35;

/** Запасное окружение — «комната с лампой» со страниц вещей (`setLight('warm')`), когда снимка комнаты нет. */
function tentScene(): { scene: Scene; dispose(): void } {
  const scene = new Scene();
  const made: { dispose(): void }[] = [];
  const add = (m: Mesh) => {
    made.push(m.geometry, m.material as MeshBasicMaterial);
    scene.add(m);
  };
  add(
    new Mesh(
      new SphereGeometry(5, 24, 16),
      new MeshBasicMaterial({ color: new Color(0.018, 0.021, 0.027), side: BackSide }),
    ),
  );
  const panel = (pos: Vector3, size: [number, number], rgb: [number, number, number]) => {
    const m = new Mesh(
      new PlaneGeometry(size[0], size[1]),
      new MeshBasicMaterial({ color: new Color(...rgb), side: DoubleSide }),
    );
    m.position.copy(pos);
    m.lookAt(0, 0, 0);
    add(m);
  };
  panel(new Vector3(-0.5, 0.62, 0.26).normalize().multiplyScalar(2.2), [1.0, 0.8], [26, 20, 15.5]);
  panel(new Vector3(-1.2, 1.9, 0.9), [2.2, 1.2], [0.5, 0.36, 0.25]);
  panel(new Vector3(2.4, 0.5, -1.6), [2.2, 2.6], [0.5, 0.66, 0.95]);
  panel(new Vector3(0, -2.2, 0.4), [3, 3], [0.09, 0.06, 0.04]);
  return {
    scene,
    dispose() {
      for (const d of made) d.dispose();
    },
  };
}

/** Кубическая карта из шести граней половинной точности (как `loadEnv` демо). */
function cubeOf(data: Uint16Array, n: number): { cube: CubeTexture; dispose(): void } {
  const faces = Array.from({ length: 6 }, (_, f) => {
    const t = new DataTexture(
      data.subarray(f * n * n * 4, (f + 1) * n * n * 4),
      n,
      n,
      RGBAFormat,
      HalfFloatType,
    );
    t.needsUpdate = true;
    return t;
  });
  const cube = new CubeTexture(faces);
  cube.format = RGBAFormat;
  cube.type = HalfFloatType;
  cube.colorSpace = LinearSRGBColorSpace;
  cube.minFilter = LinearFilter;
  cube.magFilter = LinearFilter;
  cube.generateMipmaps = false;
  cube.needsUpdate = true;
  return {
    cube,
    dispose() {
      cube.dispose();
      for (const t of faces) t.dispose();
    },
  };
}

/** Сторона снимка окружения при программной отрисовке, точек (T-54). */
const SOFT_ENV = 64;

/**
 * Сборщик снимка окружения. Без видеокарты (T-54) снимок — 64 точки на сторону вместо 256: свёртки
 * three.js берут по 256 выборок на каждую точку снимка, и на процессоре сборка шла 0,5–0,7 с при
 * каждом взятии вещи в руки. Отражения на металле и лаке при этом те же на глаз (сверено кадрами
 * стойки, ручки и телефона). Меньше 256 сборщик сам не делает — размер подменяется у его
 * внутреннего `_setSize`; уйдёт это имя в новой версии three.js — снимок просто снова станет
 * полным (медленнее, но верно).
 */
function pmrem(gl: WebGLRenderer): PMREMGenerator {
  const pm = new PMREMGenerator(gl);
  if (softGl(gl)) {
    const inner = pm as unknown as { _setSize?: (n: number) => void; _cubeSize: number };
    if (typeof inner._setSize === 'function')
      inner._setSize = () => {
        inner._cubeSize = SOFT_ENV;
      };
  }
  return pm;
}

/**
 * Окружение сцены: снимок комнаты при этой лампе (в нём отражаются металл, лак и стекло); нет его —
 * запасное, собранное кодом. Одно и то же у вещи в руках и у вещей на столе.
 */
export function useRoomEnv(room: RoomLight | null | undefined, lamp: Lamp): void {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const invalidate = useThree((s) => s.invalidate);
  // Снимки обоих состояний лампы держатся до конца сцены: переключение — подмена готового. Прежний
  // снимок остаётся, пока не готов новый: кадр без окружения заставил бы каждую вещь собрать программу
  // материала заново, дважды (с 3D-устройствами на столе — секунды, T-38).
  const made = useRef(new Map<string, Texture>());
  /** Снимки, которые сейчас собираются, и «сцена ушла» (собранное после этого — сразу освободить). */
  const making = useRef(new Map<string, Promise<Texture | null>>());
  const gone = useRef(false);
  useEffect(() => {
    const all = made.current;
    gone.current = false;
    return () => {
      gone.current = true;
      if (scene.environment && [...all.values()].includes(scene.environment))
        scene.environment = null;
      for (const t of all.values()) t.dispose();
      all.clear();
    };
  }, [scene]);
  useEffect(() => {
    if (room === undefined) return;
    let live = true;
    const size = (l: Lamp) => room?.states[l].env ?? 0;
    // Запасное окружение (снимка комнаты нет) от лампы не зависит — одно на оба состояния.
    const keyOf = (l: Lamp) => (room && size(l) ? `${l}:${size(l)}` : 'tent');
    const put = (tex: Texture) => {
      const n = size(lamp);
      scene.environmentIntensity =
        room && n ? (room.states[lamp].envInt ?? 1) : lamp === 'on' ? 0.3 : 0.12;
      scene.environment = tex;
      invalidate();
    };
    /** Собрать снимок для лампы `l` (один раз; второй вызов ждёт первого). */
    const build = (l: Lamp): Promise<Texture | null> => {
      const key = keyOf(l);
      const have = made.current.get(key);
      if (have) return Promise.resolve(have);
      const going = making.current.get(key);
      if (going) return going;
      const n = size(l);
      const job = (room && n ? roomEnv(l, n) : Promise.resolve(null))
        .then((data) => {
          if (gone.current) return null;
          const pm = pmrem(gl);
          let tex: Texture;
          if (data) {
            const c = cubeOf(data, n);
            tex = pm.fromCubemap(c.cube).texture;
            c.dispose();
          } else {
            const t = tentScene();
            tex = pm.fromScene(t.scene, 0.02).texture;
            t.dispose();
          }
          pm.dispose();
          made.current.set(key, tex);
          return tex;
        })
        .finally(() => making.current.delete(key));
      making.current.set(key, job);
      return job;
    };
    // Снимок второго состояния лампы собирается заранее, следом за первым (T-40e): иначе первый
    // щелчок по цепочке лампы замирал на сборке снимка (без видеокарты — на полсекунды).
    const warmOther = () => void build(lamp === 'on' ? 'off' : 'on').catch(() => null);
    const ready = made.current.get(keyOf(lamp));
    if (ready) {
      put(ready);
      warmOther();
      return;
    }
    void build(lamp).then((tex) => {
      if (!live || !tex) return;
      put(tex);
      warmOther();
    });
    return () => {
      live = false;
    };
  }, [gl, scene, room, lamp, invalidate]);
}

export function HandLight({ frame }: { frame: PropFrame }) {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const invalidate = useThree((s) => s.invalidate);
  const aspect = useThree((s) => s.size.width / Math.max(1, s.size.height));
  const unit = propScale(frame.size, aspect);
  const ls = Math.max(1, frame.ls ?? 1);
  const lamp: Lamp = useLamp((s) => s.on) ? 'on' : 'off';
  const [room, setRoom] = useState<RoomLight | null | undefined>(undefined);
  useEffect(() => {
    let live = true;
    void roomLight().then((m) => {
      if (live) setRoom(m);
    });
    return () => {
      live = false;
    };
  }, []);

  // Тон — как у кадров комнаты.
  useEffect(() => {
    const was = [gl.toneMapping, gl.toneMappingExposure] as const;
    gl.toneMapping = AgXToneMapping;
    gl.toneMappingExposure = room?.states[lamp].exp ?? 1;
    invalidate();
    return () => {
      gl.toneMapping = was[0];
      gl.toneMappingExposure = was[1];
    };
  }, [gl, room, lamp, invalidate]);

  useRoomEnv(room, lamp);

  // Источники: свои у рук и источники комнаты, переведённые к вещи перед камерой комнаты.
  const rig = useMemo(() => {
    const g = new Group();
    const key = new PointLight(0xffffff, 0, 0, 2);
    const rim = new DirectionalLight(0xe6e2da, 0);
    const amb = new AmbientLight(0xfff2e2, 0);
    const far = new Group();
    g.add(key, rim, rim.target, amb, far);
    return { g, key, rim, amb, far };
  }, []);
  useEffect(() => {
    scene.add(rig.g);
    return () => {
      scene.remove(rig.g);
      for (const l of [rig.key, rig.rim, rig.amb]) l.dispose();
    };
  }, [scene, rig]);
  useEffect(() => {
    const k = lamp === 'on' ? 1 : 0;
    rig.key.color.setRGB(lerp(0.78, 1, k), 0.86, lerp(1, 0.66, k));
    rig.key.intensity = KEY_CD * ls * ls * lerp(KEY_NIGHT, 1, k) * unit * unit;
    rig.key.position.set(...KEY_AT).multiplyScalar(ls * unit);
    rig.rim.intensity = RIM * lerp(0.5, 1, k);
    rig.rim.position.set(-3, 1, -4).normalize();
    rig.rim.target.position.set(0, 0, 0);
    rig.amb.intensity = AMB * lerp(0.5, 1, k);
    for (const l of [...rig.far.children]) {
      rig.far.remove(l);
      (l as { dispose?: () => void }).dispose?.();
    }
    if (room) {
      const cam = new Vector3(...room.cam.pos);
      const inv = new Quaternion(...room.cam.quat).invert();
      // Вещь в руках — перед камерой комнаты, на расстоянии кадра.
      const d = HAND_CAM_Z / unit;
      const toHand = (p: readonly [number, number, number]) =>
        new Vector3(...p)
          .sub(cam)
          .applyQuaternion(inv)
          .add(new Vector3(0, 0, d))
          .multiplyScalar(unit);
      for (const s of room.states[lamp].lights) {
        if (!(s.intensity > 0)) continue;
        const l =
          s.spot && s.target
            ? new SpotLight(0xffffff, 0, s.distance * unit, s.angle ?? 1, s.penumbra ?? 0, s.decay)
            : new PointLight(0xffffff, 0, s.distance * unit, s.decay);
        l.color.setRGB(...s.color);
        l.intensity = s.intensity * unit * unit;
        l.position.copy(toHand(s.pos));
        rig.far.add(l);
        if (l instanceof SpotLight && s.target) {
          l.target.position.copy(toHand(s.target));
          rig.far.add(l.target);
        }
      }
    }
    invalidate();
  }, [rig, room, lamp, unit, ls, invalidate]);
  return null;
}

/**
 * Своё окружение зеркальному металлу и лаку (ART-110; `tentSphere` и `setLight('warm')` со страниц
 * вещей): полосы «софтбоксов» с резкими краями, по которым хром и узнаётся, и тёплая панель лампы.
 * В снимке тёмной комнаты зеркалу отражать нечего — вещь читается чёрной, без металла. Лампа
 * погашена — те же полосы холодные и слабее, панели лампы нет.
 */
const TENT_K = 2.6;
const TENT_BANDS = [
  [0.1, 1],
  [0.19, 0.3],
  [0.35, 0.92],
  [0.435, 0.24],
  [0.47, 0.7],
  [0.55, 0.03 / TENT_K],
  [0.76, 0.45 / TENT_K],
  [1, 0.18 / TENT_K],
] as const;

function tentEnv(gl: WebGLRenderer, lamp: Lamp): Texture {
  const c = document.createElement('canvas');
  c.width = 4;
  c.height = 256;
  const g = c.getContext('2d');
  if (g) {
    const gr = g.createLinearGradient(0, 0, 0, 256);
    let p0 = 0;
    for (const [p1, v] of TENT_BANDS) {
      const k = Math.round(Math.min(1, v) * 255);
      gr.addColorStop(Math.min(p1, p0 + 0.008), `rgb(${k},${k},${k})`);
      gr.addColorStop(p1, `rgb(${k},${k},${k})`);
      p0 = p1;
    }
    g.fillStyle = gr;
    g.fillRect(0, 0, 4, 256);
  }
  const map = new CanvasTexture(c);
  map.colorSpace = NoColorSpace;
  const tint: readonly [number, number, number] =
    lamp === 'on' ? [0.34, 0.26, 0.18] : [0.1, 0.12, 0.16];
  const scene = new Scene();
  const made: { dispose(): void }[] = [map];
  const add = (m: Mesh) => {
    made.push(m.geometry, m.material as MeshBasicMaterial);
    scene.add(m);
  };
  add(
    new Mesh(
      new SphereGeometry(5, 24, 32),
      new MeshBasicMaterial({
        map,
        color: new Color(TENT_K * tint[0], TENT_K * tint[1], TENT_K * tint[2]),
        side: BackSide,
      }),
    ),
  );
  if (lamp === 'on') {
    const m = new Mesh(
      new PlaneGeometry(1.0, 0.8),
      new MeshBasicMaterial({ color: new Color(26, 20, 15.5), side: DoubleSide }),
    );
    m.position.set(-0.5, 0.62, 0.26).normalize().multiplyScalar(2.2);
    m.lookAt(0, 0, 0);
    add(m);
  }
  const pm = pmrem(gl);
  const tex = pm.fromScene(scene, 0.02).texture;
  pm.dispose();
  for (const d of made) d.dispose();
  return tex;
}

/** Дать вещи своё окружение для хрома и лака; следует за лампой комнаты. `k` — множитель (0,5 в демо). */
export function useTentEnv(
  dev: { userData: { setEnv(t: Texture | null, k?: number | null): void } } | null,
  k = 0.5,
) {
  const gl = useThree((s) => s.gl);
  const lamp: Lamp = useLamp((s) => s.on) ? 'on' : 'off';
  useEffect(() => {
    if (!dev) return;
    const tex = tentEnv(gl, lamp);
    dev.userData.setEnv(tex, k);
    return () => {
      dev.userData.setEnv(null);
      tex.dispose();
    };
  }, [dev, gl, lamp, k]);
}
