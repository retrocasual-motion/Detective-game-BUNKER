import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import {
  type Group,
  type Intersection,
  type Mesh,
  type MeshStandardMaterial,
  Object3D,
} from 'three';
import { gameNow, hhmm } from '../clock.ts';
import { reducedMotion } from '../motion.ts';
import { usePhoneImages } from '../phone/images.ts';
import { phoneDate } from '../phone/PhoneView.tsx';
import { phoneHome } from '../phone/phoneHome.ts';
import { useGame } from '../store.ts';
import { SETTLED, useAnimate } from './animate.ts';
import { type Focus, useScreenAnchor, useSpot } from './Held3D.tsx';
import { buildPhone48, PHONE48 } from './phone48/phone48.js';
import { paintPhoneFace } from './phoneFace.ts';
import { anchorAt } from './props/anchor.ts';
import { metalEnv } from './props/env.ts';
import type { PropFrame } from './props/frame.ts';
import { useKeys } from './props/keys.ts';
import { useTentEnv } from './props/stage.tsx';
import { useProp } from './props/useProp.ts';
import { useTexture } from './shapes.tsx';
import { paintTexture } from './texture.ts';

/**
 * Телефон Габриэля в руках (48; 4c-2, WM-B — автор 17.11): модель `design/props-web/phone48`
 * (ART-70…73, ART-125; прогон, этап 5) — сенсорный моноблок 2009 года без марок: чёрный глянец
 * лица, хромированный обод, тёмно-синие спинка и рамка, ярлык бюро на спинке (вместо плашки
 * «Изъято»). Экран уже горит: экран блокировки. Щелчок по экрану — вплотную, экран живой. Три
 * кнопки под экраном нажимаются: средняя — на главный экран, зелёная — журнал звонков (после
 * кода), красная только нажимается. До кода ни одна не уводит с экрана блокировки.
 */

/** Охват в руках: телефон стоит лицом к игроку — 104 × 54 мм (как в демо). */
export const PHONE_FRAME: PropFrame = { size: [0.104, 0.054] };

/** Интерфейс игры — 240 × 400 (3 : 5), во весь экран модели 40 × 66,6 мм, без чёрных полей (ART-72). */
const WINDOW: [number, number] = [
  PHONE48.screen.x1 - PHONE48.screen.x0,
  PHONE48.screen.z1 - PHONE48.screen.z0,
];

/**
 * Вплотную — как на образцах экранов (`S41_*`): экран занимает 0,7 высоты кадра и стоит чуть выше
 * середины — мелкие строки (время сообщения, вторая строка списка) читаются при 1366 × 768; кнопки
 * под экраном видны и нажимаются, верх корпуса с динамиком уходит за край кадра.
 */
export const PHONE_FOCUS: Focus = {
  name: 'phone',
  track: true,
  fill: [0.9, 0.7],
  lift: 0.07,
};

/** В руках телефон чуть повёрнут и наклонён (блик идёт по стеклу): наклон и поворот, рад. */
const REST: [number, number] = [-0.08, 0.28];

const KEYS = [
  ['key_back', 'phone-home', 'phone-home-btn', 'Home'],
  ['key_call', 'phone-call', 'phone-call-btn', 'Вызов'],
  ['key_end', 'phone-end', 'phone-end-btn', 'Отбой'],
] as const;

export function PhoneModel({
  on,
  onUse,
  onBack,
}: {
  /** Вплотную к экрану. */
  on: boolean;
  onUse: () => void;
  /** Вплотную: щелчок по корпусу мимо экрана и кнопок — снова телефон в руках. */
  onBack: () => void;
}) {
  const dev = useProp('phone-48', buildPhone48);
  const canvas = useThree((s) => s.gl.domElement);
  const invalidate = useThree((s) => s.invalidate);
  // Корпус — металл и хром: в снимке тёмной комнаты им отражать нечего (спинка плоская, на рамке —
  // зелёный абажур). Своё окружение — как у ручки и стойки; чёрное стекло лица — в свете комнаты
  // (в тёплом окружении оно читалось коричневым).
  const env = useMemo(
    () => (dev ? { userData: { setEnv: metalEnv(dev, invalidate, ['front_panel']) } } : null),
    [dev, invalidate],
  );
  useTentEnv(env, 0.9);
  const screen = useMemo(() => (dev?.getObjectByName('screen') as Mesh | undefined) ?? null, [dev]);

  // Экран горит: экран блокировки, как на живом экране, — во весь экран модели.
  const unlocked = useGame((g) => g.materials.some((m) => m.id === 'L540'));
  const body48 = useGame((g) => g.materials.find((m) => m.id === '48')?.body ?? '');
  const started = useGame((g) => g.state?.started);
  const now = gameNow(started);
  const time = hhmm(now);
  const date = phoneDate(now);
  const images = usePhoneImages();
  const loaded = images.size;
  // Набор картинок — тот же объект: экран перерисовывается, когда пришла ещё одна.
  const face = useTexture(() => {
    const k = 0.8 / WINDOW[0];
    return paintTexture(
      WINDOW[0] * k,
      WINDOW[1] * k,
      '#000000',
      paintPhoneFace(unlocked, body48, time, date, images),
    );
  }, [unlocked, body48, time, date, loaded]);
  useEffect(() => {
    if (!dev || !screen) return;
    dev.userData.setScreenTexture(face);
    // Картинка экрана — без тональной кривой сцены: совпадает с живой разметкой поверх неё.
    (screen.material as MeshStandardMaterial).toneMapped = false;
    return () => dev.userData.setScreenTexture(null);
  }, [dev, screen, face]);

  // Плоскость живого экрана — окно по центру матрицы; ось — наружу из экрана, верх — к динамику.
  const live = useMemo(() => {
    if (!dev) return null;
    const s = PHONE48.screen;
    const o = new Object3D();
    o.position.set((s.x0 + s.x1) / 2, PHONE48.yFront, (s.z0 + s.z1) / 2);
    o.rotation.x = -Math.PI / 2;
    dev.add(o);
    return o;
  }, [dev]);
  useScreenAnchor({ current: on ? live : null }, WINDOW[0], WINDOW[1]);
  useSpot(
    { current: on ? null : live },
    {
      id: 'screen',
      label: 'Включить телефон',
      testId: 'device-use',
      onClick: onUse,
    },
  );

  // В руках — чуть вполоборота; вплотную — лицом.
  const body = useRef<Group>(null);
  useAnimate((dt) => {
    const g = body.current;
    if (!g) return false;
    const [tx, ty] = on ? [0, 0] : REST;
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

  // Кнопки под экраном: имя — по узлу под лучом (у модуля своего `keyFromHit` нет).
  useMemo(() => {
    if (!dev) return;
    const ud = dev.userData as typeof dev.userData & {
      keyFromHit?(hit: Intersection | undefined): string | null;
    };
    ud.keyFromHit = (hit) => {
      for (let o = hit?.object ?? null; o && o !== dev; o = o.parent)
        if (ud.keys.includes(o.name)) return o.name;
      return null;
    };
  }, [dev]);
  const act = (name: string) => {
    // Экран живой только вплотную и после кода: иначе кнопка просто нажимается.
    if (name === 'key_back') phoneHome.go?.();
    else if (name === 'key_call') phoneHome.calls?.();
  };
  const isScreen = (o: Object3D) => o === screen;
  const handlers = useKeys(dev, {
    press: act,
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
    () => (dev ? KEYS.map(([name]) => anchorAt(dev, name, 'up')) : null),
    [dev],
  );
  const key = (k: 0 | 1 | 2) => ({
    id: KEYS[k][1],
    label: KEYS[k][3],
    testId: KEYS[k][2],
    onClick: () => {
      dev?.userData.pressKey(KEYS[k][0], 160);
      act(KEYS[k][0]);
    },
    passive: true,
  });
  const ref = (k: number) => ({ current: anchors?.[k] ?? null });
  useSpot(ref(0), key(0));
  useSpot(ref(1), key(1));
  useSpot(ref(2), key(2));

  // Модуль лежит на спине (Y — нормаль экрана, верх на −Z): в руках телефон стоит лицом к игроку.
  return (
    <group ref={body} rotation={[REST[0], REST[1], 0]}>
      <group rotation={[Math.PI / 2, 0, 0]}>
        {dev ? <primitive object={dev} position={[0, -PHONE48.T / 2, 0]} {...handlers} /> : null}
      </group>
    </group>
  );
}
