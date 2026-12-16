import { type ThreeEvent, useThree } from '@react-three/fiber';
import { useEffect, useMemo, useRef } from 'react';
import { type Group, type Intersection, Object3D, Vector3 } from 'three';
import { reducedMotion } from '../motion.ts';
import { useRecorder } from '../radio/recorder.ts';
import { SETTLED, useAnimate } from './animate.ts';
import { type Focus, takeWheel, useScreenAnchor, useSpot } from './Held3D.tsx';
import type { PropFrame } from './props/frame.ts';
import { type Grab, useKeys } from './props/keys.ts';
import { useTentEnv } from './props/stage.tsx';
import { useProp } from './props/useProp.ts';
import { paintRl2Screen } from './radioFace.ts';
import { buildRadiopost50, RADIO50 as L, type Radiopost50 } from './radiopost50/radiopost50.js';

/**
 * Стойка радиопоста в руках (50; A-267 — изъята целиком). Вид — модель `design/props-web/radiopost50`
 * (ART-119…122; прогон, этап 5): сверху приёмник общего покрытия — шкала с карандашными метками,
 * ручка настройки, переключатель «РУЧН. / ПОИСК»; под ним регистратор RL-2 с экраном, четырьмя
 * клавишами и колесом масштаба; внизу блок питания; сзади — антенна, на крышке — ярлык бюро.
 *
 * Работа прямо на модели (автор 12.11): щелчок по регистратору или приёмнику — стойка встаёт лицом,
 * камера подъезжает к этой части (Held3D, Focus); щелчок по табличке или ярлыку — к ним. У
 * регистратора экран живой (разметка поверх плоскости экрана), клавиши «звук ⏮ / пуск / звук ⏭ /
 * метка» нажимают на корпусе. Ручку настройки и колесо масштаба ведут по кругу — они идут за
 * указателем (автор 01.12), вещь при этом не вращается; переключатель щёлкают или тянут вверх-вниз;
 * антенна складывается и выдвигается щелчком. Стойка включена (ART-120): горят лампочка, экран,
 * подсветка шкалы и клавиши, — но приёмник ничего не принимает, и запись от ручки не меняется
 * (T-4-A: игра не читает действий игрока как ответ); стойка, отложенная и взятая снова, — как при
 * изъятии (RS-A).
 */

const MM = 0.001;
/** Высота трёх приборов с зазорами, перед стойки и середины приборов по высоте, м. */
const H = (L.rx + L.rec + L.psu + 2 * L.gap) * MM;
const Z_FRONT = (L.D / 2) * MM;
const Y_RX = H / 2 - (L.rx / 2) * MM;
const Y_REC = -H / 2 + (L.psu + L.gap + L.rec / 2) * MM;

/** Охват в руках (как в демо): 403 мм по высоте кадра, 486 — по ширине; ключевой свет дальше. */
export const RADIO_FRAME: PropFrame = { size: [0.403, 0.486], ls: 4 };
/** Наклон стойки в руках (вид «как взяли», ракурс `front` страницы вещи); вплотную — лицом. */
const TILT: [number, number] = [0.16, -0.48];

export type RadioPart = 'recorder' | 'receiver' | 'plate' | 'label';

/** Экран регистратора: размер плоскости, м, и ширина его разметки, px. */
const SCREEN_M: [number, number] = [(L.screen.x1 - L.screen.x0) * MM, L.screen.h * MM];
const SCREEN_X = ((L.screen.x0 + L.screen.x1) / 2) * MM;
export const SCREEN_PX = 760;

/** Рамки частей лицом к камере (метры модели): к ним подъезжает камера. */
export const RADIO_FOCUS: Record<RadioPart, Focus> = {
  // Экран и четыре клавиши: колесо масштаба правее остаётся за кадром (его крутят, пока стойка в руках).
  recorder: {
    name: 'recorder',
    pose: { yaw: 0, pitch: 0 },
    at: [-0.05, Y_REC, Z_FRONT],
    w: 0.302,
    h: L.rec * MM,
    lift: 0.17,
    fill: [0.98, 0.5],
  },
  receiver: {
    name: 'receiver',
    pose: { yaw: 0, pitch: 0 },
    at: [0, Y_RX, Z_FRONT],
    w: 0.486,
    h: L.rx * MM,
    lift: 0.1,
  },
  plate: {
    name: 'plate',
    pose: { yaw: 0, pitch: 0 },
    at: [L.plate.x * MM, Y_RX + L.plate.y * MM, Z_FRONT],
    w: 0.08,
    h: 0.03,
    fill: [0.6, 0.4],
  },
  // Ярлык бюро — на крышке: стойка наклоняется верхом к игроку (ракурс `label` страницы вещи).
  label: {
    name: 'label',
    pose: { yaw: -0.15, pitch: 1.3 },
    at: [L.label.x * MM, H / 2, L.label.z * MM],
    w: 0.085,
    h: 0.05,
    fill: [0.6, 0.4],
  },
};

/** Шаг ручки настройки от колеса мыши и с клавиатуры (доля шкалы). */
const KNOB_STEP = 0.01;
/** Сколько шкалы проходит стрелка на радиан поворота ручки (пять оборотов на всю шкалу). */
const KNOB_K = (L.scale.t1 - L.scale.t0) / (2 * Math.PI * L.knob.turns);
/** Колесо масштаба: радиан поворота → «сила прокрутки» шкалы записи (по часовой — крупнее). */
const JOG_ZOOM = -119;

const OPTS = { power: true, tuning: 0.38, mode: 'search', antenna: true };

const KEYS = [
  ['btn_prev', 'radio-prev', 'Звук ⏮ — к прежней полосе'],
  ['btn_play', 'radio-play', 'Пуск'],
  ['btn_next', 'radio-next', 'Звук ⏭ — к следующей полосе'],
  ['btn_mark', 'radio-mark-add', 'Метка — поставить здесь'],
] as const;

/** Отметка места на стойке (метры модели); `up` — на крышке, осью наружу вверх. */
function markAt(dev: Radiopost50, x: number, y: number, z: number, up = false): Object3D {
  const o = new Object3D();
  o.position.set(x, y, z);
  if (up) o.rotation.x = -Math.PI / 2;
  dev.add(o);
  return o;
}

export function RadioStand({
  focus,
  onFocus,
  onUnfocus,
}: {
  focus: RadioPart | null;
  onFocus: (part: RadioPart) => void;
  /** Вплотную: щелчок по стойке мимо этой части — снова стойка в руках (правка автора 17.11). */
  onUnfocus: () => void;
}) {
  const dev = useProp('radiopost-50', buildRadiopost50, OPTS);
  useTentEnv(dev);
  const cam = useThree((s) => s.camera);
  const canvas = useThree((s) => s.gl.domElement);
  const rec = useRecorder.getState;
  const playing = useRecorder((r) => r.playing);

  // В руках стойка стоит вполоборота; вплотную — лицом (или крышкой, к ярлыку).
  const stand = useRef<Group>(null);
  useAnimate((dt) => {
    const g = stand.current;
    if (!g) return false;
    const [tx, ty] = focus ? [0, 0] : TILT;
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

  // Стрелка и ручка, переключатель — по состоянию приёмника; экран регистратора — по записи.
  // Вплотную к регистратору экран модели закрыт живой разметкой: холст не перерисовываем (шкалу
  // листают часто, а сцена в это время стоит).
  const covered = focus === 'recorder';
  useEffect(() => {
    if (!dev) return;
    const ud = dev.userData;
    const ctx = ud.screenCanvas.getContext('2d');
    let drawn = '';
    const apply = (r: ReturnType<typeof rec>, force = false) => {
      if (Math.abs(ud.tuning() - r.needle) > 1e-6) ud.setTuning(r.needle);
      const mode = r.mode === 'ПОИСК' ? 'search' : 'manual';
      if (ud.mode() !== mode) ud.setMode(mode);
      const key = `${Math.round(r.pos)}|${r.playing}|${r.view.from}|${r.view.to}|${r.marks.length}|${r.events.length}`;
      if (ctx && !covered && (force || key !== drawn)) {
        drawn = key;
        paintRl2Screen(ctx, ud.screenCanvas.width, ud.screenCanvas.height, r);
        ud.screenChanged();
      }
    };
    apply(rec());
    // Шрифт экрана мог подгрузиться позже первого рисунка.
    let live = true;
    void document.fonts?.ready.then(() => {
      if (live) apply(rec(), true);
    });
    const off = useRecorder.subscribe((r) => apply(r));
    return () => {
      live = false;
      off();
    };
  }, [dev, covered]);

  // Что показывает сама вещь — для автотестов и проб.
  const show = () => {
    if (!dev) return;
    canvas.dataset.antenna = dev.userData.antennaOpen() ? 'open' : 'folded';
    canvas.dataset.jog = dev.userData.jogAngle().toFixed(2);
  };
  // biome-ignore lint/correctness/useExhaustiveDependencies: отметки ставятся один раз, когда вещь построена
  useEffect(() => {
    show();
    return () => {
      delete canvas.dataset.antenna;
      delete canvas.dataset.jog;
    };
  }, [dev, canvas]);

  const toggleAntenna = () => {
    if (!dev) return;
    dev.userData.setAntenna(!dev.userData.antennaOpen());
    show();
  };
  const jog = (a: number) => {
    if (!dev) return;
    dev.userData.turnJog(a);
    // Масштаб шкалы записи — у точки перемотки, если она видна; иначе у середины.
    const { view, pos } = rec();
    const k = pos >= view.from && pos <= view.to ? (pos - view.from) / (view.to - view.from) : 0.5;
    rec().zoom(k, a * JOG_ZOOM);
    show();
  };

  /** Ручку и колесо ведут по кругу: угол указателя вокруг середины лица детали на экране. */
  const dial = (name: 'knob_tune' | 'jog', ev: PointerEvent, turn: (a: number) => void): Grab => {
    const o = dev?.getObjectByName(name);
    const r = canvas.getBoundingClientRect();
    let cx = ev.clientX;
    let cy = ev.clientY;
    if (o) {
      o.updateWorldMatrix(true, false);
      const h = (name === 'jog' ? L.jog.h : L.knob.h) * MM;
      const c = o.localToWorld(new Vector3(0, 0, h)).project(cam);
      cx = r.left + ((c.x + 1) / 2) * r.width;
      cy = r.top + ((1 - c.y) / 2) * r.height;
    }
    let a0 = Math.atan2(ev.clientY - cy, ev.clientX - cx);
    return {
      move(e) {
        const dx = e.clientX - cx;
        const dy = e.clientY - cy;
        // У самого центра угол не определён.
        if (dx * dx + dy * dy < 36) return;
        const a = Math.atan2(dy, dx);
        let d = a - a0;
        if (d > Math.PI) d -= 2 * Math.PI;
        else if (d < -Math.PI) d += 2 * Math.PI;
        a0 = a;
        // По часовой — плюс: стрелка вправо, шкала записи крупнее.
        turn(d);
      },
      end() {},
    };
  };
  /** Переключатель: щелчок — в другое положение; потянули — туда, куда тянут (вверх — «РУЧН.»). */
  const lever = (ev: PointerEvent): Grab => {
    const y0 = ev.clientY;
    let pulled = false;
    return {
      move(e) {
        const dy = e.clientY - y0;
        if (Math.abs(dy) <= 10) return;
        pulled = true;
        rec().setMode(dy < 0 ? 'РУЧН.' : 'ПОИСК');
      },
      end() {
        if (!pulled) rec().flip();
      },
    };
  };

  /** Прибор под указателем: приёмник или регистратор (по высоте точки на стойке). */
  const unitAt = (hit: Intersection): 'receiver' | 'recorder' | null => {
    if (!dev) return null;
    const p = dev.worldToLocal(hit.point.clone());
    if (Math.abs(p.x) > (L.W / 2 + 1) * MM) return null;
    if (p.y > Y_RX - (L.rx / 2 + 2) * MM) return 'receiver';
    if (Math.abs(p.y - Y_REC) <= (L.rec / 2 + 2) * MM) return 'recorder';
    return null;
  };

  const act = (name: string) => {
    if (name === 'btn_prev') rec().prevSound();
    else if (name === 'btn_play') rec().toggle();
    else if (name === 'btn_next') rec().nextSound();
    else if (name === 'btn_mark') rec().setLabeling('');
    // Что слышно в этой точке и подпись метки — на листе под регистратором: он вплотную.
    if (focus !== 'recorder') onFocus('recorder');
  };
  const handlers = useKeys(dev, {
    press: act,
    grab: (hit, ev) => {
      const p = dev?.userData.partFromHit(hit);
      if (p === 'knob_tune') return dial('knob_tune', ev, (a) => rec().turnKnob(a * KNOB_K));
      if (p === 'jog') return dial('jog', ev, jog);
      if (p === 'sw_mode') return lever(ev);
      return null;
    },
    part: (hit) => {
      if (dev?.userData.partFromHit(hit)) return true;
      const u = unitAt(hit);
      return !!u && u !== focus;
    },
    body: (hit) => {
      const p = dev?.userData.partFromHit(hit);
      if (p === 'antenna') return toggleAntenna();
      if (p === 'plate_installer') return onFocus('plate');
      if (p === 'label_bureau') return onFocus('label');
      const u = unitAt(hit);
      if (!focus) {
        if (u) onFocus(u);
        return;
      }
      // Вплотную: щелчок по панели этой части — камера на месте; по стойке мимо — снова в руках.
      if (u !== focus) onUnfocus();
    },
  });
  /** Колесо мыши над ручкой или колесом масштаба крутит их, а не приближает вещь. */
  const onWheel = (e: ThreeEvent<WheelEvent>) => {
    e.stopPropagation();
    const p = dev?.userData.partFromHit(e.intersections[0]);
    if (p !== 'knob_tune' && p !== 'jog') return;
    takeWheel();
    const up = e.nativeEvent.deltaY < 0;
    if (p === 'knob_tune') rec().turnKnob(up ? KNOB_STEP : -KNOB_STEP);
    else jog(up ? 0.42 : -0.42);
  };

  // Места частей на стойке: живой экран и невидимые кнопки (клавиатура, читалки, автотесты).
  const at = useMemo(() => {
    if (!dev) return null;
    const front = Z_FRONT + 0.002;
    return {
      screen: markAt(dev, SCREEN_X, Y_REC, Z_FRONT + 0.0005),
      recorder: markAt(dev, SCREEN_X, Y_REC, front),
      receiver: markAt(
        dev,
        ((L.scale.x0 + L.scale.x1) / 2) * MM,
        Y_RX + ((L.scale.y0 + L.scale.y1) / 2) * MM,
        front,
      ),
      knob: markAt(dev, L.knob.x * MM, Y_RX + L.knob.y * MM, Z_FRONT + L.knob.h * MM),
      sw: markAt(dev, L.sw.x * MM, Y_RX + L.sw.y * MM, Z_FRONT + 0.012),
      keys: KEYS.map((_, k) =>
        markAt(dev, (L.keys.x[k] ?? 0) * MM, Y_REC + L.keys.y * MM, Z_FRONT + 0.004),
      ),
      jog: markAt(dev, L.jog.x * MM, Y_REC + L.jog.y * MM, Z_FRONT + L.jog.h * MM),
      antenna: markAt(dev, (L.antenna.x - 20) * MM, H / 2 + 0.02, L.antenna.z * MM),
      plate: markAt(dev, L.plate.x * MM, Y_RX + L.plate.y * MM, front),
      label: markAt(dev, L.label.x * MM, H / 2 + 0.003, L.label.z * MM, true),
    };
  }, [dev]);
  const ref = (o: Object3D | undefined, on = true) => ({ current: on ? (o ?? null) : null });
  useScreenAnchor(ref(at?.screen, focus === 'recorder'), SCREEN_M[0], SCREEN_M[1]);
  useSpot(ref(at?.recorder, !focus), {
    id: 'radio-recorder',
    label: 'Работать с регистратором',
    testId: 'device-use',
    onClick: () => onFocus('recorder'),
  });
  useSpot(ref(at?.receiver, !focus), {
    id: 'radio-receiver',
    label: 'Работать с приёмником',
    testId: 'radio-receiver',
    onClick: () => onFocus('receiver'),
  });
  // Ручка, переключатель, клавиши: мышью берут саму деталь — кнопки поверх неё мышь не ловят.
  useSpot(ref(at?.knob, focus === 'receiver'), {
    id: 'radio-knob',
    label: 'Ручка настройки — повернуть вправо',
    testId: 'radio-knob',
    onClick: () => rec().turnKnob(KNOB_STEP),
    passive: true,
  });
  useSpot(ref(at?.sw, focus === 'receiver'), {
    id: 'radio-switch',
    label: 'Переключатель «РУЧН. / ПОИСК»',
    testId: 'radio-switch',
    onClick: () => rec().flip(),
    passive: true,
  });
  const key = (k: 0 | 1 | 2 | 3) => ({
    id: KEYS[k][1],
    label: k === 1 && playing ? 'Пауза' : KEYS[k][2],
    testId: KEYS[k][1],
    onClick: () => {
      dev?.userData.pressKey(KEYS[k][0], 160);
      act(KEYS[k][0]);
    },
    passive: true,
  });
  useSpot(ref(at?.keys[0], focus === 'recorder'), key(0));
  useSpot(ref(at?.keys[1], focus === 'recorder'), key(1));
  useSpot(ref(at?.keys[2], focus === 'recorder'), key(2));
  useSpot(ref(at?.keys[3], focus === 'recorder'), key(3));
  useSpot(ref(at?.jog, !focus), {
    id: 'radio-jog',
    label: 'Колесо масштаба шкалы записи — крупнее',
    testId: 'radio-jog',
    onClick: () => jog(0.42),
    passive: true,
  });
  useSpot(ref(at?.antenna, !focus), {
    id: 'radio-antenna',
    label: 'Антенна — сложить или выдвинуть',
    testId: 'radio-antenna',
    onClick: toggleAntenna,
    passive: true,
  });
  useSpot(ref(at?.plate, !focus || focus === 'receiver'), {
    id: 'radio-plate',
    label: 'Табличка на приёмнике — рассмотреть',
    testId: 'radio-plate',
    onClick: () => onFocus('plate'),
    passive: true,
  });
  useSpot(ref(at?.label, !focus), {
    id: 'radio-label',
    label: 'Ярлык бюро на крышке — рассмотреть',
    testId: 'radio-label',
    onClick: () => onFocus('label'),
    passive: true,
  });

  return (
    <group ref={stand} rotation={[TILT[0], TILT[1], 0]}>
      {dev ? <primitive object={dev} {...handlers} onWheel={onWheel} /> : null}
    </group>
  );
}
