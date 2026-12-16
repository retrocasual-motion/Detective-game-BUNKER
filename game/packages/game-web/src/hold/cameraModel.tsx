import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import {
  CanvasTexture,
  type Group,
  type Mesh,
  type MeshStandardMaterial,
  type Object3D,
} from 'three';
import { beep } from '../camera/beep.ts';
import { CAMERA_PX } from '../camera/CameraScreen.tsx';
import { useCamera } from '../camera/camera.ts';
import { frameTime } from '../camera/frames.ts';
import { useShots } from '../camera/images.ts';
import { reducedMotion } from '../motion.ts';
import { useGame } from '../store.ts';
import { SETTLED, useAnimate } from './animate.ts';
import { buildCamera24, CAMERA24 } from './camera24/camera24.js';
import { paintCameraFace } from './cameraFace.ts';
import { type Focus, useScreenAnchor, useSpot } from './Held3D.tsx';
import { anchorAt, type Face, screenAt } from './props/anchor.ts';
import { metalEnv } from './props/env.ts';
import type { PropFrame } from './props/frame.ts';
import { useKeys } from './props/keys.ts';
import { useTentEnv } from './props/stage.tsx';
import { useProp } from './props/useProp.ts';

/**
 * Камера инженера в руках (24; A-268 — изъята сама камера с картой внутри; автор 17.11: «как
 * телефон»): модель `design/props-web/camera24` (ART-74…77, ART-124; прогон, этап 5) — компактная
 * камера 2009 года без марок: шлифованный металл, хромированное кольцо объектива с оливковой
 * каймой, сзади экран 4:3 и блок кнопок, сверху спуск и питание, ярлык бюро на стороне объектива
 * (вместо плашки «Изъято»). Вертят как вещь; щелчок по экрану — камера встаёт задней стороной к
 * игроку, экран живой (`CameraScreen`). Двенадцать кнопок нажимаются на самом корпусе: под
 * указателем уходят, отпустили на месте — действие, повели — это поворот вещи.
 */

/** Охват в руках: камера лицом — 57 × 95 мм (как в демо). */
export const CAMERA_FRAME: PropFrame = { size: [0.057, 0.095] };

/** Сила своего окружения металла (доля от полного, как `k` у `useTentEnv`). */
const TENT = 0.5;

/** Наклон «как взяли в руки» — видно бок и верх; вплотную — задней стороной ровно. */
const TILT: [number, number] = [0.18, 0.5];

/**
 * Вплотную: вся задняя сторона — экран и кнопки; под ней место листу описания кадра. Экран живой —
 * разметка, не текстура: граница приближения текстур здесь не действует (`close`).
 */
export const CAMERA_FOCUS: Focus = {
  name: 'camera',
  pose: { yaw: 0, pitch: 0 },
  at: [0, 0, CAMERA24.T / 2],
  w: CAMERA24.W,
  h: CAMERA24.H + 0.004,
  lift: 0.15,
  fill: [0.9, 0.55],
  close: true,
};

/** Кнопки корпуса: имя у модуля, отметка для клавиатуры и читалок, подпись, где стоит. */
const KEYS: readonly {
  key: string;
  id: string;
  label: string;
  node: string;
  face: Face;
  shift?: readonly [number, number, number];
}[] = [
  // Кольцо стрелок: «влево» для смотрящего на экран — на стороне +X вещи.
  {
    key: 'btn_left',
    id: 'camera-left',
    label: 'Влево — предыдущий кадр; в меню — значение',
    node: 'pad_ring',
    face: 'back',
    shift: [0.72, 0, 0],
  },
  {
    key: 'btn_right',
    id: 'camera-right',
    label: 'Вправо — следующий кадр; в меню — значение',
    node: 'pad_ring',
    face: 'back',
    shift: [-0.72, 0, 0],
  },
  {
    key: 'btn_up',
    id: 'camera-up',
    label: 'Вверх · DISP — сведения о кадре',
    node: 'pad_ring',
    face: 'back',
    shift: [0, 0.72, 0],
  },
  {
    key: 'btn_down',
    id: 'camera-down',
    label: 'Вниз — в миниатюрах и меню',
    node: 'pad_ring',
    face: 'back',
    shift: [0, -0.72, 0],
  },
  { key: 'btn_ok', id: 'camera-set', label: 'SET', node: 'btn_ok', face: 'back' },
  { key: 'btn_menu', id: 'camera-menu', label: 'MENU', node: 'btn_menu', face: 'back' },
  { key: 'btn_home', id: 'camera-home', label: 'HOME — миниатюры', node: 'btn_home', face: 'back' },
  {
    key: 'btn_play',
    id: 'camera-play',
    label: 'Слайд-шоу — пуск и стоп',
    node: 'btn_play',
    face: 'back',
  },
  {
    key: 'btn_zoom_w',
    id: 'camera-w',
    label: 'Рычажок зума — W (дальше, миниатюры)',
    node: 'zoom_rocker',
    face: 'back',
    shift: [0.5, 0, 0],
  },
  {
    key: 'btn_zoom_t',
    id: 'camera-t',
    label: 'Рычажок зума — T (ближе)',
    node: 'zoom_rocker',
    face: 'back',
    shift: [-0.5, 0, 0],
  },
  // Спуск и питание — сверху корпуса; отметки смотрят туда же, куда экран: с клавиатуры кнопки
  // доступны и вплотную, когда верх корпуса виден с ребра.
  {
    key: 'btn_shutter',
    id: 'camera-shutter',
    label: 'Спуск — к текущему кадру',
    node: 'btn_shutter',
    face: 'back',
  },
  {
    key: 'btn_power',
    id: 'camera-power',
    label: 'Питание — погасить и включить экран',
    node: 'btn_power',
    face: 'back',
  },
];

/**
 * Что делает кнопка: всё — из просмотра камеры (`useCamera`), новых экранов нет (раскладка —
 * ART-109, схема `S44_keymap`). Экран горит и «Mute: Off» — кнопка пищит.
 */
function act(key: string) {
  const c = useCamera.getState();
  if (!c.mute && (!c.off || key === 'btn_power' || key === 'btn_play')) beep();
  const fn: Record<string, () => void> = {
    btn_left: c.left,
    btn_right: c.right,
    btn_up: c.up,
    btn_down: c.down,
    btn_ok: c.set,
    btn_menu: c.menu,
    btn_home: c.home,
    btn_play: c.play,
    btn_zoom_w: c.wide,
    btn_zoom_t: c.tele,
    btn_shutter: c.shutter,
    btn_power: c.power,
  };
  fn[key]?.();
}

/** Холст экрана в руках: логические 320 × 240, вдвое крупнее (текстура 640 × 480, ART-108). */
const FACE_K = 2;

export function CameraDevice({
  on,
  onUse,
  onBack,
}: {
  on: boolean;
  onUse: () => void;
  /** Вплотную: щелчок по корпусу мимо экрана и кнопок — снова камера в руках. */
  onBack: () => void;
}) {
  const dev = useProp('camera-24', buildCamera24);
  const canvas = useThree((s) => s.gl.domElement);
  const invalidate = useThree((s) => s.invalidate);
  // Корпус почти целиком металл (ART-74: «чтобы ощущалось, что металлическая»): своё окружение —
  // как у ручки, стойки и телефона; в снимке комнаты на пояске отражается зелёный абажур.
  const env = useMemo(
    () => (dev ? { userData: { setEnv: metalEnv(dev, invalidate) } } : null),
    [dev, invalidate],
  );
  useTentEnv(env, TENT);
  const body = useRef<Group>(null);
  useAnimate((dt) => {
    const g = body.current;
    if (!g) return false;
    const [tx, ty] = on ? [0, 0] : TILT;
    const left = Math.abs(tx - g.rotation.x) + Math.abs(ty - g.rotation.y);
    if (left === 0) return false;
    if (reducedMotion() || left < SETTLED) {
      g.rotation.x = tx;
      g.rotation.y = ty;
      return true;
    }
    const k = 1 - Math.exp(-dt * 10);
    g.rotation.x += (tx - g.rotation.x) * k;
    g.rotation.y += (ty - g.rotation.y) * k;
    return true;
  });

  // Экран: тот же вид, что у живого экрана вплотную, — красками в холст; погашен — чёрное стекло.
  const screen = useMemo(() => (dev?.getObjectByName('screen') as Mesh | undefined) ?? null, [dev]);
  const face = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = CAMERA_PX[0] * FACE_K;
    c.height = CAMERA_PX[1] * FACE_K;
    return new CanvasTexture(c);
  }, []);
  useEffect(() => () => face.dispose(), [face]);
  const cam = useCamera();
  const { off, frame } = cam;
  const props973 = useGame((g) => g.materials.find((m) => m.id === 'L973')?.body ?? '');
  const time = props973 ? frameTime(props973, frame) : null;
  const shots = useShots();
  const loaded = shots.size;
  // biome-ignore lint/correctness/useExhaustiveDependencies: loaded — пришёл ещё один снимок
  useEffect(() => {
    if (!dev || !screen) return;
    canvas.dataset.power = off ? 'off' : 'on';
    if (off) {
      dev.userData.setScreenTexture(null);
      return;
    }
    const draw = () => {
      const ctx = (face.image as HTMLCanvasElement).getContext('2d');
      if (!ctx) return;
      paintCameraFace(ctx, FACE_K, { ...cam, time, shots });
      face.needsUpdate = true;
      dev.userData.setScreenTexture(face);
      // Картинка экрана — без тональной кривой сцены: совпадает с живой разметкой поверх неё.
      (screen.material as MeshStandardMaterial).toneMapped = false;
    };
    draw();
    // Шрифт экрана мог подгрузиться позже первого рисунка.
    let live = true;
    void document.fonts?.ready.then(() => {
      if (live) draw();
    });
    return () => {
      live = false;
    };
  }, [dev, screen, canvas, face, cam, off, time, shots, loaded]);
  useEffect(
    () => () => {
      delete canvas.dataset.power;
      delete canvas.dataset.key;
    },
    [canvas],
  );

  // Плоскость живого экрана — по узлу матрицы; камера экраном к игроку (модуль — экраном в −Z).
  const live = useMemo(() => (dev ? screenAt(dev, 'screen', 'back') : null), [dev]);
  useScreenAnchor({ current: on ? (live?.o ?? null) : null }, live?.w ?? 1, live?.h ?? 1);
  useSpot(
    { current: on ? null : (live?.o ?? null) },
    { id: 'screen', label: 'Посмотреть кадры', testId: 'device-use', onClick: onUse },
  );

  const press = (key: string) => {
    act(key);
    // Что стало на экране, видно вплотную.
    if (!on) onUse();
  };
  const isScreen = (o: Object3D) => o === screen;
  const handlers = useKeys(dev, {
    press,
    part: (hit) => !on && isScreen(hit.object),
    body: (hit) => {
      if (on) onBack();
      else if (isScreen(hit.object)) onUse();
    },
    // Какая кнопка сейчас утоплена — для автотестов и проб.
    shown: (name, down) => {
      canvas.dataset.key = down ? name : '';
    },
  });

  // Невидимые кнопки у кнопок корпуса — клавиатура и читалки; мышь жмёт саму кнопку.
  const anchors = useMemo(
    () => (dev ? KEYS.map((k) => anchorAt(dev, k.node, k.face, k.shift)) : null),
    [dev],
  );
  return (
    <group ref={body} rotation={[TILT[0], TILT[1], 0]}>
      <group rotation={[0, Math.PI, 0]}>
        {dev ? <primitive object={dev} {...handlers} /> : null}
      </group>
      {KEYS.map((k, i) => (
        <KeySpot
          key={k.key}
          at={anchors?.[i] ?? null}
          id={k.id}
          label={k.label}
          onClick={() => {
            dev?.userData.pressKey(k.key, 160);
            press(k.key);
          }}
        />
      ))}
    </group>
  );
}

/** Невидимая кнопка у кнопки корпуса. */
function KeySpot({
  at,
  id,
  label,
  onClick,
}: {
  at: Object3D | null;
  id: string;
  label: string;
  onClick: () => void;
}) {
  useSpot({ current: at }, { id, label, testId: id, onClick, passive: true });
  return null;
}
