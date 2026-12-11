import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import { Box3, Object3D, Vector3 } from 'three';
import { useFreeArea } from '../device/deviceView.tsx';
import { reducedMotion } from '../motion.ts';
import { MediaPlayer, type Player, usePlayer } from '../player/MediaPlayer.tsx';
import { useGame } from '../store.ts';
import Held3D, { type Focus, useSpot } from './Held3D.tsx';
import { buildPen49, type Pen49 } from './pen49/pen49.js';
import type { PropFrame } from './props/frame.ts';
import { useKeys } from './props/keys.ts';
import { useTentEnv } from './props/stage.tsx';
import { useProp } from './props/useProp.ts';

/**
 * Ручка-диктофон Мики (49; PL-A, ART-86): модель `design/props-web/pen49` (ART-110…113; прогон,
 * этап 5) — чёрный лак и хром, три кнопки, лампочка, флажок вещдока. В руках её вертят; щелчок по
 * корпусу — вплотную: ручка сверху, под ней плеер с расшифровкой. Кнопки нажимают и на самой ручке
 * (назад, пуск и пауза, вперёд) — это тот же плеер, что и строка под ней. Экрана на ручке нет:
 * номер записи — «N из 7» в интерфейсе (ID-A). Пока запись идёт, горит красная лампочка; смена
 * записи — лампочка мигает.
 */

/** Охват в руках: ручка лежит вдоль кадра — 140 мм по ширине (как в демо). */
const FRAME: PropFrame = { size: [0.036, 0.14], ls: 1.3 };

/** Вплотную: ручка кнопками к игроку в верхней части кадра, под ней — плеер. */
const PEN_FOCUS: Focus = {
  name: 'pen',
  pose: { yaw: 0, pitch: 0.1 },
  at: [0, 0, 0],
  w: 0.15,
  h: 0.03,
  lift: 0.27,
  fill: [0.8, 0.2],
};

/** Сколько хром и лак берут от окружения — числа страницы вещи. */
const PEN_OPTS = { chromeEnv: 1.4, lacquerEnv: 0.55 };

const KEYS = [
  ['btn_prev', 'pen-prev', 'Назад'],
  ['btn_play', 'pen-play', 'Пуск и пауза'],
  ['btn_next', 'pen-next', 'Вперёд'],
] as const;

/** Точка на вещи для отметки кнопки: середина детали, осью Z — к игроку. */
function anchorAt(dev: Pen49, name: string): Object3D {
  const o = new Object3D();
  const node = dev.getObjectByName(name);
  if (node) {
    dev.updateMatrixWorld(true);
    const c = new Box3().setFromObject(node).getCenter(new Vector3());
    dev.worldToLocal(c);
    o.position.copy(c);
  }
  dev.add(o);
  return o;
}

function Pen({ on, player, onUse }: { on: boolean; player: Player; onUse: () => void }) {
  const dev = useProp('pen-49', buildPen49, PEN_OPTS);
  useTentEnv(dev);
  const p = useRef(player);
  p.current = player;

  // Лампочка: горит, пока запись идёт; смена записи — мигнула.
  const canvas = useThree((s) => s.gl.domElement);
  useEffect(() => {
    dev?.userData.setLamp(player.playing);
    // Что показывает сама вещь — для автотестов и проб.
    if (dev) canvas.dataset.lamp = player.playing ? 'on' : 'off';
  }, [dev, canvas, player.playing]);
  const shown = useRef(player.file);
  useEffect(() => {
    if (!dev || shown.current === player.file) return;
    shown.current = player.file;
    if (!reducedMotion()) dev.userData.blinkLamp(1);
  }, [dev, player.file]);

  const act = (name: string) => {
    if (name === 'btn_prev') p.current.back();
    else if (name === 'btn_play') p.current.toggle();
    else if (name === 'btn_next') p.current.fwd();
    // Что играет, видно в плеере под ручкой — он вплотную.
    if (!on) onUse();
  };
  const handlers = useKeys(dev, {
    press: act,
    body: () => {
      if (!on) onUse();
    },
  });

  const anchors = useMemo(() => (dev ? KEYS.map(([name]) => anchorAt(dev, name)) : null), [dev]);
  const body = useRef<Object3D>(null);
  useSpot(on ? NONE : body, {
    id: 'pen',
    label: 'Включить диктофон',
    testId: 'device-use',
    onClick: onUse,
  });
  // Кнопки ручки: в руках — для клавиатуры и читалок (мышь жмёт саму кнопку); вплотную те же
  // кнопки есть у плеера под ручкой, здесь остаётся только отметка места.
  const key = (k: 0 | 1 | 2) => ({
    id: KEYS[k][1],
    label: `${KEYS[k][2]} (кнопка на ручке)`,
    testId: KEYS[k][1],
    onClick: () => {
      dev?.userData.pressKey(KEYS[k][0], 160);
      act(KEYS[k][0]);
    },
    passive: true,
    silent: on,
  });
  const ref = (k: number) => ({ current: anchors?.[k] ?? null });
  useSpot(ref(0), key(0));
  useSpot(ref(1), key(1));
  useSpot(ref(2), key(2));

  if (!dev) return null;
  return (
    <>
      <primitive object={dev} {...handlers} />
      <group ref={body} position={[-0.02, 0, 0.006]} />
    </>
  );
}

const NONE = { current: null };

/** Под ручкой вплотную: плеер — те же назад, пуск, вперёд, шкала, «N из 7» и расшифровка. */
function PenSheet({ body, player }: { body: string; player: Player }) {
  const area = useFreeArea();
  return (
    <div
      className="pen-view"
      data-testid="pen-view"
      style={{ left: area.center || undefined }}
      onPointerDown={(e) => e.stopPropagation()}
    >
      <div className="pen-frame">
        <MediaPlayer materialId="49" body={body} pen player={player} />
      </div>
    </div>
  );
}

export function PenHeld({ title }: { title: string }) {
  const on = useGame((g) => g.pen);
  const body = useGame((g) => g.materials.find((m) => m.id === '49')?.body ?? '');
  const player = usePlayer(body);
  const g = useGame.getState;
  // Ручку убрали из рук — «вплотную» кончилось вместе с ней.
  useEffect(
    () => () => {
      if (useGame.getState().pen) useGame.setState({ pen: false });
    },
    [],
  );
  return (
    <Held3D
      mode="free"
      half={[1.6, 1.2]}
      prop={FRAME}
      label={title}
      onClose={() => g().closePen(false)}
      focus={on ? PEN_FOCUS : null}
      onUnfocus={() => g().closePen()}
      extra={on ? <PenSheet body={body} player={player} /> : null}
    >
      <Pen on={on} player={player} onUse={() => g().openPen()} />
    </Held3D>
  );
}
