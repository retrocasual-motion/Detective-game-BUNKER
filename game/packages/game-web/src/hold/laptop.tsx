import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import { type Group, type Mesh, Object3D } from 'three';
import { LAPTOP_PX } from '../laptop/LaptopView.tsx';
import { reducedMotion } from '../motion.ts';
import { useGame } from '../store.ts';
import { SETTLED, useAnimate } from './animate.ts';
import { useScreenAnchor, useSpot } from './Held3D.tsx';
import { buildLaptop47 } from './laptop47/laptop47.js';
import { paintLaptopFace } from './laptopFace.ts';
import { anchorAt } from './props/anchor.ts';
import type { PropFrame } from './props/frame.ts';
import { useKeys } from './props/keys.ts';
import { lightScreen } from './props/screen.ts';
import { useProp } from './props/useProp.ts';
import { StickerBottom } from './StickerBottom.tsx';
import { useTexture } from './shapes.tsx';
import { paintTexture } from './texture.ts';

/**
 * Ноутбук Адама в руках (47; 4c-1, WM-B — автор 17.11): модель `design/props-web/laptop47`
 * (ART-62…64, ART-91, ART-126; прогон, этап 5) — угольный пластик, клавиатура, кант и линия у
 * тачпада кобальт-циан, ярлык бюро на крышке (вместо плашки «Изъято»), наклейка HEXON на дне
 * (L947 — `StickerBottom`). Взяли в руки — крышка открывается (движение — у модуля); экран уже
 * горит: вход или приветствие. Щелчок по экрану — вплотную: ноутбук встаёт экраном прямо к
 * камере, экран живой — разметка на плоскости экрана. Кнопки тачпада и питания утапливаются под
 * указателем; действий у них нет.
 */

/** Крышка открыта на 110° — как на странице вещи. */
const OPEN = 1.92;
/** В руках ноутбук чуть наклонён клавиатурой к игроку и повёрнут: наклон и поворот, рад. */
const REST: [number, number] = [0.3, -0.3];

/**
 * Охват в руках, м: открытый ноутбук в этой позе — 318 мм по высоте и 390 по ширине. По высоте он
 * занимает две трети кадра (правило «55 % высоты» — для закрытой вещи в демо: 0,55 × 318 / 270).
 */
export const LAPTOP_FRAME: PropFrame = { size: [0.27, 0.39], ls: 3 };

const KEYS = [
  ['btn_pad_l', 'laptop-pad-l', 'Левая кнопка тачпада'],
  ['btn_pad_r', 'laptop-pad-r', 'Правая кнопка тачпада'],
  ['btn_power', 'laptop-power', 'Кнопка питания'],
] as const;

/** Модуль строит наклейку и её блеск из двух файлов рядом с папкой карт (T-37). */
const STICKER = '/api/prop/laptop-47/sticker/sticker_47_v4_';
const OPTS = {
  lidAngle: 0,
  stickerScale: 0.8,
  stickerUrl: `${STICKER}rgba.png`,
  stickerUrlLow: `${STICKER}rgba_low.png`,
  stickerRoughUrl: `${STICKER}rough.png`,
  stickerRoughUrlLow: `${STICKER}rough_low.png`,
};

export function LaptopModel({
  on,
  onUse,
  onBack,
}: {
  /** Вплотную к экрану. */
  on: boolean;
  onUse: () => void;
  /** Вплотную: щелчок по корпусу мимо экрана — снова ноутбук в руках. */
  onBack: () => void;
}) {
  const dev = useProp('laptop-47', buildLaptop47, OPTS);
  const canvas = useThree((s) => s.gl.domElement);
  const screen = useMemo(() => (dev?.getObjectByName('screen') as Mesh | undefined) ?? null, [dev]);

  // Крышка: взяли в руки — открывается (разгон, остановка и покачивание петли — у модуля);
  // «Уменьшить движение» — открыта сразу.
  useEffect(() => {
    if (!dev) return;
    const ud = dev.userData;
    const mark = () => {
      canvas.dataset.lid = ud.lidAngle > OPEN - 0.01 ? 'open' : 'moving';
    };
    let live = true;
    let wait = 0;
    if (reducedMotion()) {
      ud.setLidAngle(OPEN);
      mark();
    } else {
      mark();
      // Первый кадр с вещью тяжёлый (шейдеры, карты): ход крышки начинается после него, иначе
      // начало движения пропадает.
      wait = requestAnimationFrame(() => {
        wait = requestAnimationFrame(() => {
          if (live) void ud.animateLid(OPEN).then(() => live && mark());
        });
      });
    }
    return () => {
      live = false;
      cancelAnimationFrame(wait);
      delete canvas.dataset.lid;
    };
  }, [dev, canvas]);

  // Экран горит: вход или приветствие — та же картинка, что у живого экрана. Экран модели —
  // 306 × 192 мм, разметка — 1280 × 800: картинка ложится от верхнего края, полоска в полмиллиметра
  // под ней — чёрная.
  const unlocked = useGame((g) => g.materials.some((m) => m.id === 'L560'));
  const face = useTexture(
    () =>
      paintTexture(2.5, (2.5 * 192) / 306, '#000000', (p) =>
        paintLaptopFace(unlocked)({ ...p, h: (p.w * LAPTOP_PX[1]) / LAPTOP_PX[0] }),
      ),
    [unlocked],
  );
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    if (!screen) return;
    const off = lightScreen(screen, face);
    invalidate();
    return off;
  }, [screen, face, invalidate]);

  // Плоскость живого экрана: от верхнего края экрана модели, в пропорции разметки.
  const live = useMemo(() => {
    if (!screen) return null;
    const { width, height } = (screen.geometry as unknown as { parameters: Record<string, number> })
      .parameters as { width: number; height: number };
    const h = (width * LAPTOP_PX[1]) / LAPTOP_PX[0];
    const o = new Object3D();
    o.position.set(0, (height - h) / 2, 0);
    screen.add(o);
    return { o, w: width, h };
  }, [screen]);
  useScreenAnchor({ current: on ? (live?.o ?? null) : null }, live?.w ?? 1, live?.h ?? 1);
  useSpot(
    { current: on ? null : (live?.o ?? null) },
    { id: 'screen', label: 'Открыть ноутбук', testId: 'device-use', onClick: onUse },
  );

  // В руках — вполоборота, клавиатурой к игроку; вплотную — экран прямо к камере (крышка открыта
  // на 110°, база с уклоном: ноутбук наклоняется на остаток).
  const body = useRef<Group>(null);
  const facing = dev ? OPEN - Math.PI / 2 - slope(dev.userData.dims) : 0;
  useAnimate((dt) => {
    const g = body.current;
    if (!g) return false;
    const [tx, ty] = on ? [facing, 0] : REST;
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

  const isScreen = (o: Object3D) => o === screen;
  const handlers = useKeys(dev, {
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

  // Кнопки тачпада и питания: мышь жмёт саму кнопку; действий у них нет (решит автор), поэтому
  // отметки — только место для мыши и автотестов, клавиатура и читалки их не видят.
  const anchors = useMemo(
    () => (dev ? KEYS.map(([name]) => anchorAt(dev, name, 'up')) : null),
    [dev],
  );
  const key = (k: 0 | 1 | 2) => ({
    id: KEYS[k][1],
    label: KEYS[k][2],
    testId: KEYS[k][1],
    onClick: () => {
      dev?.userData.pressKey(KEYS[k][0], 160);
    },
    passive: true,
    silent: true,
  });
  const ref = (k: number) => ({ current: on ? null : (anchors?.[k] ?? null) });
  useSpot(ref(0), key(0));
  useSpot(ref(1), key(1));
  useSpot(ref(2), key(2));

  // Середина открытого ноутбука — в середине кадра: вещь вертится вокруг неё, а не вокруг дна.
  const mid = useMemo<[number, number, number]>(() => {
    if (!dev) return [0, 0, 0];
    const d = dev.userData.dims;
    const tipY = d.hingeY + d.lidDepth * Math.sin(OPEN);
    const tipZ = d.hingeZ + d.lidDepth * Math.cos(OPEN);
    return [0, -tipY / 2, -(Math.min(-d.D / 2, tipZ) + d.D / 2) / 2];
  }, [dev]);

  return (
    <group ref={body} rotation={[REST[0], REST[1], 0]}>
      {dev ? <primitive object={dev} position={mid} {...handlers} /> : null}
      <StickerBottom dev={dev} />
    </group>
  );
}

/** Уклон базы (клин: сзади выше) — на него крышка наклонена сверх своего угла, рад. */
const slope = (d: { HB: number; HF: number; D: number }) => Math.atan((d.HB - d.HF) / d.D);
